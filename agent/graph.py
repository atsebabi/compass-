from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.tools import (
    extract_facts,
    check_program_eligibility,
    search_local_resources,
    generate_packet,
    generate_application_drafts,
)
from agent.programs import get_all_programs


# ── Node 1: extract_node — NEMOTRON NANO-9B ─────────────────────────────────

def extract_node(state: AgentState) -> AgentState:
    try:
        state["reasoning_trace"].append("Analyzing your situation...")
        state["reasoning_trace"].append("[Nemotron Nano-9b] Reading and extracting key facts...")

        facts = extract_facts(state["user_input"])
        state["extracted_facts"] = facts

        state["reasoning_trace"].append(f"Understood: {facts.get('raw_summary', 'Situation parsed')}")
        state["reasoning_trace"].append(
            f"Household of {facts.get('household_size', 1)}, "
            f"monthly income: ${facts.get('monthly_income', 0):.0f}, "
            f"location: {facts.get('city', 'San Jose')}, CA"
        )
    except Exception as e:
        state["reasoning_trace"].append(f"Error in extraction: {e}")
        state["extracted_facts"] = {"monthly_income": None}
    return state


# ── Node 2: eligibility_node — Pure Python ───────────────────────────────────

def eligibility_node(state: AgentState) -> AgentState:
    try:
        state["reasoning_trace"].append("Checking eligibility across 5 federal programs...")

        facts = state["extracted_facts"]
        programs = get_all_programs()

        for program in programs:
            result = check_program_eligibility(facts, program)
            state["programs_checked"].append(result)

            if result["eligible"]:
                state["eligible_programs"].append(result)
                state["reasoning_trace"].append(
                    f"\u2713 {result['program_name']}: qualifies \u2014 "
                    f"estimated ${result['estimated_monthly_benefit']}/month"
                )
            else:
                state["reasoning_trace"].append(
                    f"\u2717 {result['program_name']}: {result.get('disqualifier') or result['reason']}"
                )

        count = len(state["eligible_programs"])
        total = sum(p["estimated_monthly_benefit"] for p in state["eligible_programs"])
        state["reasoning_trace"].append(
            f"Found {count} qualifying programs \u2014 up to ${total}/month in support"
        )
    except Exception as e:
        state["reasoning_trace"].append(f"Error in eligibility check: {e}")
    return state


# ── Node 3: search_node — Tavily ────────────────────────────────────────────

def search_node(state: AgentState) -> AgentState:
    try:
        city = state["extracted_facts"].get("city", "San Jose")
        state["reasoning_trace"].append(f"Searching for local offices in {city}...")

        search_results = {}
        # Limit to top 3 eligible programs to stay within time budget
        for program in state["eligible_programs"][:3]:
            result = search_local_resources(program["program_name"], city)
            search_results[program["program_id"]] = result
            if result.get("search_successful"):
                state["reasoning_trace"].append(
                    f"Found local {program['program_name']} resources in {city}"
                )

        state["extracted_facts"]["_search_results"] = search_results
        state["reasoning_trace"].append("Building your personalized benefit packet...")
    except Exception as e:
        state["reasoning_trace"].append(f"Search encountered an issue: {e}")
        state["extracted_facts"]["_search_results"] = {}
    return state


# ── Node 4: packet_node — NEMOTRON SUPER-120B ───────────────────────────────

def packet_node(state: AgentState) -> AgentState:
    try:
        state["reasoning_trace"].append("[Nemotron Super-120b] Synthesizing eligibility results...")

        search_results = state["extracted_facts"].pop("_search_results", {})
        packet = generate_packet(
            state["extracted_facts"],
            state["eligible_programs"],
            search_results,
        )
        state["final_packet"] = packet
        state["action_steps"] = packet.get("immediate_next_steps", [])

        total = packet.get("total_monthly_estimate", 0)
        state["reasoning_trace"].append(
            f"Eligibility complete. You qualify for ${total}/month in support."
        )
        state["reasoning_trace"].append("Generating pre-filled application drafts...")
    except Exception as e:
        state["reasoning_trace"].append(f"Error generating packet: {e}")
        state["final_packet"] = {"greeting": "We found programs that can help.", "programs": state["eligible_programs"]}
    return state


# ── Node 5: apply_node — NEMOTRON SUPER-120B (NEW) ──────────────────────────

def apply_node(state: AgentState) -> AgentState:
    try:
        state["reasoning_trace"].append(
            "[Nemotron Super-120b] Pre-filling application forms with your information..."
        )

        drafts = generate_application_drafts(
            state["extracted_facts"],
            state["eligible_programs"],
        )
        state["application_drafts"] = drafts

        program_count = len(drafts)
        avg_completion = int(
            sum(d["completion_percentage"] for d in drafts.values()) / max(program_count, 1)
        )

        state["reasoning_trace"].append(
            f"Done. {program_count} application drafts ready \u2014 "
            f"approximately {avg_completion}% pre-filled from your situation."
        )
        state["reasoning_trace"].append(
            "Download your packet and walk in ready to apply."
        )
    except Exception as e:
        state["reasoning_trace"].append(f"Error generating applications: {e}")
        state["application_drafts"] = {}
    return state


# ── Guard: should_continue ───────────────────────────────────────────────────

def should_continue(state: AgentState) -> str:
    facts = state.get("extracted_facts", {})
    if not facts or facts.get("monthly_income") is None:
        return "error"
    return "continue"


# ── Graph Wiring ─────────────────────────────────────────────────────────────

builder = StateGraph(AgentState)

builder.add_node("extract", extract_node)
builder.add_node("eligibility", eligibility_node)
builder.add_node("search", search_node)
builder.add_node("packet", packet_node)
builder.add_node("apply", apply_node)

builder.set_entry_point("extract")

builder.add_conditional_edges(
    "extract",
    should_continue,
    {"continue": "eligibility", "error": END},
)

builder.add_edge("eligibility", "search")
builder.add_edge("search", "packet")
builder.add_edge("packet", "apply")
builder.add_edge("apply", END)

compass_graph = builder.compile()


# ── Verification ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import json

    initial_state = {
        "user_input": (
            "I'm a 34-year-old single mom in San Jose with 2 kids ages 4 and 7. "
            "I just lost my warehouse job. My only income is $800/month from gig work."
        ),
        "extracted_facts": {},
        "programs_checked": [],
        "eligible_programs": [],
        "action_steps": [],
        "reasoning_trace": [],
        "final_packet": {},
        "application_drafts": {},
    }

    print("Running Compass agent (5 nodes)...\n")
    result = compass_graph.invoke(initial_state)

    print("=== REASONING TRACE ===")
    for line in result["reasoning_trace"]:
        print(f"  {line}")

    print(f"\n=== ELIGIBLE PROGRAMS ({len(result['eligible_programs'])}) ===")
    for p in result["eligible_programs"]:
        print(f"  \u2713 {p['program_name']}: ${p['estimated_monthly_benefit']}/mo")

    print(f"\n=== APPLICATION DRAFTS ({len(result['application_drafts'])}) ===")
    for program_id, draft in result["application_drafts"].items():
        print(f"  {draft['program_name']}: {draft['completion_percentage']}% pre-filled")
        for flag in draft.get("special_flags", []):
            print(f"    \u2691 {flag}")
