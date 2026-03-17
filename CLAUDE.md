# Compass — AI Benefits Navigator
## Claude Code Project Context

You are helping build **Compass**, an AI agent built for the NVIDIA + SJSU "Agents for Impact" hackathon. You have 2 hours. Every decision should optimize for: working demo first, polish second.

---

## What We're Building

Compass is a multi-step agentic system that takes a vulnerable person's situation described in plain language and returns a complete benefits eligibility packet — which programs they qualify for, estimated monthly amounts, what documents to bring, where to apply locally, AND a pre-filled application draft for each qualifying program ready to walk in with.

**This is not a chatbot.** It is a LangGraph agent with 5 nodes, real tool calls, two Nemotron models with distinct roles, and a streaming reasoning trace visible to judges.

---

## The Demo Input (memorize this)

```
"I'm a 34-year-old single mom in San Jose with 2 kids ages 4 and 7.
I just lost my warehouse job. My only income is $800/month from gig work."
```

**Expected output:** 4 eligible programs, ~$1,366/month in combined support, local application links, documents checklist, and pre-filled application drafts for each program ready to download.

---

## Two Nemotron Models — Distinct Roles

This is a true multi-agent system using two models with intentionally different roles:

| Model | Role | Why |
|-------|------|-----|
| `nvidia/nemotron-nano-9b-v2` | **Extract Agent** — fast, cheap, reads raw text | Speed — extraction does not need heavy reasoning |
| `nvidia/nemotron-super-120b-a12b` | **Reasoning Agent** — heavyweight | Complex eligibility logic + application generation |

When judges ask: "We use two Nemotron models with distinct roles — Nano for fast extraction, Super for deep reasoning. Same architecture NVIDIA recommends in their own agent tutorials."

---

## Tech Stack

| Layer | Tool | Why |
|-------|------|-----|
| Extract LLM | nvidia/nemotron-nano-9b-v2 via OpenRouter | Fast, cheap extraction |
| Reasoning LLM | nvidia/nemotron-super-120b-a12b via OpenRouter | Deep reasoning + application generation |
| Agent | LangGraph StateGraph | Explicit in judging criteria |
| Web search | Tavily | Recommended in hackathon docs |
| Backend | FastAPI + SSE streaming | Lightweight, demo-friendly |
| Frontend | v0.app → Vercel | $30 credit, deploy in 1 prompt |
| Fallback | USE_MOCK=true in .env | Always-working demo mode |

---

## Project Structure

```
compass/
├── CLAUDE.md
├── .env
├── .env.example
├── main.py
├── requirements.txt
└── agent/
    ├── __init__.py
    ├── state.py
    ├── programs.py
    ├── tools.py
    ├── graph.py
    └── mock.py
```

---

## Agent Architecture (5 Nodes)

```
User input (natural language)
        ↓
[Node 1: extract_node]  ← NEMOTRON NANO-9B
  → Fast extraction: age, income, household, location
  → Appends to reasoning_trace

        ↓
[Node 2: eligibility_node]  ← Pure Python
  → Loops through all 5 programs
  → FPL threshold check per program
  → No LLM needed — deterministic logic

        ↓
[Node 3: search_node]  ← Tavily
  → Searches local application offices per city
  → Attaches local links to eligible programs

        ↓
[Node 4: packet_node]  ← NEMOTRON SUPER-120B
  → Synthesizes eligibility results
  → Generates human-readable benefit packet
  → Formats cards, next steps, documents list

        ↓
[Node 5: apply_node]  ← NEMOTRON SUPER-120B
  → For each eligible program generates pre-filled
    application form using already-extracted facts
  → Stores in state["application_drafts"]
  → THE NEW WOW FEATURE

        ↓
Output: eligibility cards + application drafts + streaming trace
```

---

## AgentState Shape

```python
class AgentState(TypedDict):
    user_input: str
    extracted_facts: dict
    programs_checked: list
    eligible_programs: list
    action_steps: list
    reasoning_trace: list[str]
    final_packet: dict
    application_drafts: dict    # NEW: keyed by program_id
```

---

## The 5 Programs (California, 2024)

1. SNAP — food assistance, 130% FPL limit, up to $766/mo for household of 3
2. Medi-Cal — Medicaid, 138% FPL, $0 premium for qualifying families
3. CHIP / Healthy Families — children under 19, 266% FPL
4. LIHEAP — energy assistance, ~$300 one-time
5. WIC — women/infants/children, 185% FPL, ~$50/mo food vouchers

2024 FPL by household size:
1: $15,060 | 2: $20,440 | 3: $25,820 | 4: $31,200 | 5: $36,580 | 6: $41,960

---

## Application Draft Schema

```python
{
    "program_id": str,
    "program_name": str,
    "form_fields": {
        "applicant_name": str,
        "date_of_birth": str,
        "phone_number": str,
        "address": str,
        "household_members": list,
        "monthly_gross_income": str,
        "income_sources": list,
        "employment_status": str,
        "special_notes": str,
        # program-specific fields added per program
    },
    "special_flags": list[str],
    "estimated_processing_time": str,
    "application_url": str,
    "completion_percentage": int,
}
```

---

## OpenRouter Setup

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

NANO_MODEL = "nvidia/nemotron-nano-9b-v2"
SUPER_MODEL = "nvidia/nemotron-super-120b-a12b"
FALLBACK_MODEL = "nvidia/llama-3.1-nemotron-70b-instruct"
```

---

## SSE Event Types

The streaming endpoint yields three event types:

```
{"type": "trace", "text": str}           → reasoning trace line
{"type": "result", "packet": dict}       → eligibility cards
{"type": "applications", "drafts": dict} → pre-filled application forms
{"type": "done"}                         → stream complete
{"type": "error", "message": str}        → something went wrong
```

---

## Non-Negotiable Rules

1. Mock mode must always work. USE_MOCK=true bypasses all API calls. Test before demo.
2. Never crash in front of judges. Wrap every API call in try/except.
3. The reasoning trace must be visible. Wow moment #1.
4. Application drafts must render in the UI. Wow moment #2.
5. Stop coding at T-20 minutes. Mock mode. Three full runs. Practice the pitch.

---

## The Two Wow Moments

WOW #1 — The reasoning trace (eligibility check phase)
Judges watch Nemotron thinking through income thresholds in real time.
Say: "This is the agent reasoning, not retrieving."

WOW #2 — The application draft (after eligibility cards appear)
Click "Prepare My Application" on the SNAP card. A pre-filled form appears.
Say: "The agent already knows everything the form asks for. Instead of making
Maria re-enter the same information in government language — Compass fills it
for her. She downloads this and walks into the office ready to go."

---

## Judging Criteria Mapping

Creativity        → two-model architecture + pre-fill is unexpected and novel
Functionality     → live demo, stable, 5 real agent nodes, application generation
Scope             → polished end-to-end, feels finished, downloadable output
Presentation      → Maria narrative + two wow moments in 3 minutes
NVIDIA Tools      → NIM + Tavily + LangGraph + Vercel + two Nemotron models
Nemotron Models   → Nano extracts, Super reasons and generates — distinct roles

---

## The Pitch (memorize this opening)

"Every year, $80 billion in federal benefits go unclaimed. Not because people
don't qualify — because the system is a labyrinth. Maria is a single mom in
San Jose who just lost her job. She has $800 a month and two kids. She knows
help exists. She has no idea where to start. And even if she finds the right
program, the application forms are designed to make her give up halfway through.
Compass solves both problems. Watch."

---

## Build Prompts — Execute In Order

01_scaffold.md    → project structure + FastAPI skeleton
02_programs.md    → eligibility rules database
03_tools.md       → tool functions with two Nemotron models
04_graph.md       → LangGraph StateGraph with 5 nodes including apply_node
05_api.md         → streaming SSE endpoint with 3 event types
06_mock.md        → fallback mock output including application drafts
07_harden.md      → error handling + end-to-end test

Frontend (run in parallel around prompt 05):
08_frontend.md    → paste into v0.app — includes application modal
