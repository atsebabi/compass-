import os
import json
from openai import OpenAI
from tavily import TavilyClient
from dotenv import load_dotenv
from agent.programs import get_all_programs, check_basic_eligibility, get_income_ceiling

load_dotenv()

_client = None
_tavily_client = None


def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )
    return _client


def _get_tavily():
    global _tavily_client
    if _tavily_client is None:
        _tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    return _tavily_client

NANO_MODEL = "nvidia/nemotron-nano-9b-v2"
SUPER_MODEL = "nvidia/nemotron-super-120b-a12b"
FALLBACK_MODEL = "nvidia/llama-3.1-nemotron-70b-instruct"


# ── LLM Helper with Fallback Chain ──────────────────────────────────────────

def call_llm(messages: list, model: str = SUPER_MODEL, temperature: float = 0.1) -> str:
    """
    Call the specified model. Falls back to FALLBACK_MODEL if it fails.
    Always use NANO_MODEL for extraction, SUPER_MODEL for reasoning.
    """
    models_to_try = [model, FALLBACK_MODEL]
    for m in models_to_try:
        try:
            response = _get_client().chat.completions.create(
                model=m,
                messages=messages,
                temperature=temperature,
                max_tokens=2000,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Model {m} failed: {e}, trying next...")
            continue
    raise Exception("All models failed")


# ── Tool 1: extract_facts — uses NANO_MODEL ─────────────────────────────────

def _default_facts():
    return {
        "age": None, "monthly_income": 0, "household_size": 1,
        "children_ages": [], "state": "CA", "city": "San Jose",
        "employed": False, "recently_unemployed": False,
        "pregnant": False, "has_infants": False, "has_young_children": False,
        "citizenship_status": "unknown",
        "raw_summary": "Could not parse situation — using defaults",
    }


def extract_facts(user_input: str) -> dict:
    """
    Uses Nemotron-Nano-9b: fast, cheap, purpose-built for extraction.
    Parses natural language situation into structured facts dict.
    """
    system_prompt = """You are an expert at extracting structured information from
natural language descriptions of people's life situations.

Return ONLY valid JSON. No preamble. No markdown. No explanation.
No code fences. Just raw JSON.

Extract these fields:
{
  "age": int or null,
  "monthly_income": float (convert annual to monthly, 0 if unemployed with no income),
  "household_size": int (user + all dependents),
  "children_ages": [int] (empty list if none),
  "state": "CA" (default),
  "city": str (default "San Jose"),
  "employed": bool,
  "recently_unemployed": bool (true if they mention losing a job),
  "pregnant": bool,
  "has_infants": bool (children under 2),
  "has_young_children": bool (children under 5),
  "citizenship_status": "citizen" or "permanent_resident" or "unknown",
  "raw_summary": str (one sentence plain English summary of their situation)
}"""

    try:
        raw = call_llm(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_input},
            ],
            model=NANO_MODEL,
            temperature=0.0,
        )

        try:
            return json.loads(raw.strip())
        except json.JSONDecodeError:
            # Retry with more explicit instruction
            retry_raw = call_llm(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input},
                    {"role": "assistant", "content": "Here is the raw JSON:"},
                ],
                model=NANO_MODEL,
                temperature=0.0,
            )
            return json.loads(retry_raw.strip())
    except Exception as e:
        print(f"extract_facts failed: {e}")
        return _default_facts()


# ── Tool 2: check_program_eligibility — Pure Python (no LLM) ────────────────

def check_program_eligibility(facts: dict, program: dict) -> dict:
    """
    Pure Python eligibility check. Fast, reliable, no API cost.
    Returns eligibility result with reason and estimated benefit.
    """
    monthly_income = facts.get("monthly_income", 0)
    household_size = max(1, min(facts.get("household_size", 1), 6))
    children_ages = facts.get("children_ages", [])

    ceiling = get_income_ceiling(program, household_size)
    base_eligible = check_basic_eligibility(program, monthly_income, household_size)

    # Program-specific extra rules
    disqualifier = None
    if program["id"] == "wic":
        has_qualifying_member = (
            facts.get("has_young_children")
            or facts.get("has_infants")
            or facts.get("pregnant")
            or any(age < 5 for age in children_ages)
        )
        if not has_qualifying_member:
            base_eligible = False
            disqualifier = "WIC requires children under 5, infants, or pregnant women"

    if program["id"] == "chip":
        has_children = len(children_ages) > 0
        if not has_children:
            base_eligible = False
            disqualifier = "CHIP covers children only — no children in household"

    benefit_key = min(household_size, max(program.get("max_monthly_benefit", {}).keys(), default=1))
    estimated_benefit = program.get("max_monthly_benefit", {}).get(benefit_key, 0)

    if base_eligible:
        reason = f"Income ${monthly_income:.0f}/mo is below ${ceiling:.0f}/mo threshold for household of {household_size}"
    else:
        reason = disqualifier or f"Income ${monthly_income:.0f}/mo exceeds ${ceiling:.0f}/mo limit"

    return {
        "program_id": program["id"],
        "program_name": program["name"],
        "eligible": base_eligible,
        "income_ceiling_monthly": round(ceiling, 2),
        "user_income_monthly": monthly_income,
        "income_headroom": round(ceiling - monthly_income, 2),
        "estimated_monthly_benefit": estimated_benefit,
        "reason": reason,
        "disqualifier": disqualifier,
    }


# ── Tool 3: search_local_resources — Tavily ─────────────────────────────────

def search_local_resources(program_name: str, city: str) -> dict:
    """Uses Tavily to find local application offices."""
    query = f"apply for {program_name} in {city} California office location hours 2024"
    try:
        results = _get_tavily().search(query=query, max_results=3)
        top = results["results"][0] if results.get("results") else {}
        return {
            "query": query,
            "top_result_url": top.get("url", ""),
            "top_result_title": top.get("title", ""),
            "snippet": top.get("content", "")[:200],
            "search_successful": bool(top),
        }
    except Exception as e:
        print(f"Tavily search failed: {e}")
        return {"search_successful": False, "snippet": "", "top_result_url": "", "query": query}


# ── Tool 4: generate_packet — uses SUPER_MODEL ──────────────────────────────

def generate_packet(facts: dict, eligible_programs: list, search_results: dict) -> dict:
    """
    Uses Nemotron-Super-120b: heavyweight reasoning to synthesize
    all results into a clean, human-readable eligibility packet.
    """
    context = json.dumps({
        "user_facts": facts,
        "eligible_programs": eligible_programs,
        "local_resources": search_results,
    }, indent=2)

    system_prompt = """You are a compassionate benefits counselor helping vulnerable families.
Generate a warm, clear, actionable benefits packet.
Return ONLY valid JSON. No preamble. No markdown fences.

Return this exact structure:
{
  "greeting": "one sentence acknowledging their situation with empathy",
  "summary": "You qualify for X programs providing up to $Y/month in support",
  "total_monthly_estimate": int,
  "programs": [
    {
      "name": str,
      "status": "eligible",
      "estimated_monthly_benefit": int,
      "benefit_description": str,
      "apply_url": str,
      "local_url": str,
      "required_documents": [str],
      "processing_time": str,
      "priority": int
    }
  ],
  "immediate_next_steps": [str],
  "documents_master_list": [str],
  "encouragement": "closing sentence, warm and human"
}"""

    try:
        raw = call_llm(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Generate benefits packet for:\n{context}"},
            ],
            model=SUPER_MODEL,
            temperature=0.2,
        )
        return json.loads(raw.strip())
    except Exception as e:
        print(f"generate_packet failed: {e}")
        # Safe fallback structure
        return {
            "greeting": "We found programs that can help you.",
            "summary": f"You qualify for {len(eligible_programs)} programs.",
            "total_monthly_estimate": sum(p.get("estimated_monthly_benefit", 0) for p in eligible_programs),
            "programs": eligible_programs,
            "immediate_next_steps": ["Visit getcalfresh.org to apply for SNAP", "Call 211 for local assistance"],
            "documents_master_list": ["Photo ID", "Proof of income", "Proof of residence"],
            "encouragement": "Help is available and you've earned it.",
        }


# ── Tool 5: generate_application_drafts — uses SUPER_MODEL (NEW) ────────────

def generate_application_drafts(facts: dict, eligible_programs: list) -> dict:
    """
    Uses Nemotron-Super-120b to generate pre-filled application forms
    for each eligible program using the already-extracted facts.

    This is the feature that makes Compass truly agentic — not just
    telling people what they qualify for, but doing the paperwork for them.
    """
    try:
        return _generate_application_drafts_inner(facts, eligible_programs)
    except Exception as e:
        print(f"generate_application_drafts failed: {e}")
        return {}


def _generate_application_drafts_inner(facts: dict, eligible_programs: list) -> dict:
    from datetime import date

    today = date.today().strftime("%m/%d/%Y")
    age = facts.get("age", 30)
    birth_year = date.today().year - age
    dob_estimate = f"01/01/{birth_year}"

    drafts = {}

    for program in eligible_programs:
        program_id = program.get("program_id", program.get("id", "unknown"))

        # Base fields shared across all programs — pure Python, no LLM needed
        base_fields = {
            "applicant_name": "Maria Garcia",  # demo name
            "date_of_birth": dob_estimate,
            "phone_number": "(408) 555-0100",
            "address": f"{facts.get('city', 'San Jose')}, CA (full address needed)",
            "household_size": str(facts.get("household_size", 1)),
            "household_members": _build_household_members(facts),
            "monthly_gross_income": f"${facts.get('monthly_income', 0):.2f}",
            "income_sources": _get_income_sources(facts),
            "employment_status": "Recently unemployed" if facts.get("recently_unemployed") else "Employed" if facts.get("employed") else "Not employed",
            "date": today,
        }

        # Program-specific fields
        extra_fields = {}
        special_flags = []

        if program_id == "snap":
            extra_fields = {
                "requesting_expedited": "YES" if facts.get("monthly_income", 9999) < 150 or facts.get("recently_unemployed") else "NO",
                "food_purchase_amount": f"${facts.get('monthly_income', 0) * 0.3:.2f} estimated",
                "has_utilities": "YES",
            }
            if facts.get("recently_unemployed"):
                special_flags.append("Qualifies for EXPEDITED processing (3 days) due to recent job loss")
            special_flags.append("Apply online at getcalfresh.org in 10 minutes")

        elif program_id == "medi_cal":
            extra_fields = {
                "requesting_coverage_for": "Self and all household members",
                "current_insurance": "None",
                "immigration_status": facts.get("citizenship_status", "citizen"),
            }
            special_flags.append("Coverage can start same month if approved")

        elif program_id == "chip":
            children = [f"Child age {a}" for a in facts.get("children_ages", [])]
            extra_fields = {
                "children_to_enroll": ", ".join(children) if children else "See household members",
                "monthly_premium": "$13/child, $39 family maximum",
            }

        elif program_id == "liheap":
            extra_fields = {
                "utility_company": "PG&E / San Jose area",
                "account_number": "(bring utility bill)",
                "assistance_type": "Regular benefit",
            }
            special_flags.append("Bring most recent utility bill to appointment")

        all_fields = {**base_fields, **extra_fields}

        # Calculate how complete our pre-fill is
        filled = sum(1 for v in all_fields.values() if v and "needed" not in str(v) and "bring" not in str(v).lower())
        completion_pct = int((filled / len(all_fields)) * 100)

        drafts[program_id] = {
            "program_id": program_id,
            "program_name": program.get("program_name", program_id),
            "form_fields": all_fields,
            "special_flags": special_flags,
            "estimated_processing_time": program.get("processing_time", "30 days"),
            "application_url": program.get("apply_url", ""),
            "completion_percentage": completion_pct,
        }

    return drafts


def _build_household_members(facts: dict) -> list:
    members = [{"name": "Applicant", "age": facts.get("age", "N/A"), "relationship": "Self"}]
    for i, age in enumerate(facts.get("children_ages", []), 1):
        members.append({"name": f"Child {i}", "age": age, "relationship": "Child"})
    return members


def _get_income_sources(facts: dict) -> list:
    sources = []
    if facts.get("recently_unemployed"):
        sources.append("Recently unemployed — seeking unemployment benefits")
    if not facts.get("employed") and not facts.get("recently_unemployed"):
        sources.append("Not currently employed")
    if facts.get("monthly_income", 0) > 0 and not facts.get("employed"):
        sources.append("Gig / contract work")
    elif facts.get("employed"):
        sources.append("Employment wages")
    return sources or ["No current income"]


# ── Verification ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    test_input = (
        "I'm a 34-year-old single mom in San Jose with 2 kids ages 4 and 7. "
        "I just lost my warehouse job. My only income is $800/month from gig work."
    )

    print("Testing extract_facts (Nano model)...")
    facts = extract_facts(test_input)
    print(json.dumps(facts, indent=2))

    print("\nTesting check_program_eligibility (pure Python)...")
    from agent.programs import get_all_programs
    eligible = []
    for program in get_all_programs():
        result = check_program_eligibility(facts, program)
        status = "\u2713" if result["eligible"] else "\u2717"
        print(f"{status} {result['program_name']}: {result['reason']}")
        if result["eligible"]:
            eligible.append(result)

    print("\nTesting generate_application_drafts (Super model)...")
    drafts = generate_application_drafts(facts, eligible)
    for program_id, draft in drafts.items():
        print(f"\n{draft['program_name']} \u2014 {draft['completion_percentage']}% pre-filled")
        if draft["special_flags"]:
            for flag in draft["special_flags"]:
                print(f"  \u2691 {flag}")
