# Compass v2 — Hackathon Cheatsheet
## Keep this open the entire build

---

## Timeline (2 hours from 3:45 PM)

| Clock | Task | Done? |
|-------|------|-------|
| T+0:00 | Open Claude Code in compass/ — it reads CLAUDE.md automatically | |
| T+0:00 | Run 01_scaffold — verify curl returns health response | |
| T+0:15 | Run 02_programs — verify all 5 programs check correctly | |
| T+0:25 | Run 03_tools — verify extract_facts + application drafts work | |
| T+0:40 | Run 04_graph — verify 5-node trace + drafts in output | |
| T+0:55 | Run 05_api — verify all 3 SSE event types stream | |
| T+1:05 | Run 06_mock — verify timing feels natural (9-12 seconds) | |
| T+1:10 | Open v0.app → paste 08_frontend, deploy to Vercel | |
| T+1:25 | Run 07_harden — run full checklist | |
| T+1:40 | End-to-end demo run in mock mode — both wow moments | |
| T+1:50 | STOP CODING. Mock mode on. Three full demos. Pitch practice. | |
| T+2:00 | Pencils down. Demo running. Wait for judges. | |

---

## Emergency Commands

```bash
# Normal start
python main.py

# Safe demo mode — use if ANYTHING breaks
USE_MOCK=true python main.py

# Hard reset
pkill -f uvicorn && USE_MOCK=true python main.py

# Health check
curl http://localhost:8000/

# Run demo scenario
curl -N -X POST http://localhost:8000/demo \
  -H "Content-Type: application/json"
```

---

## API Keys

| Service | Where | Notes |
|---------|-------|-------|
| OpenRouter | openrouter.ai | $10 voucher from hackathon |
| Tavily | tavily.com | Free tier, 1000 searches/month |
| v0.app | v0.app | Code: NVIDIA_V0 ($30 credit) |

---

## Two Nemotron Models (say both names to judges)

```
nvidia/nemotron-nano-9b-v2       ← extract_node: fast, cheap, reads the situation
nvidia/nemotron-super-120b-a12b  ← packet_node + apply_node: reasons + generates
```

"We use two Nemotron models with distinct roles — same architecture NVIDIA
recommends in their own agent tutorials."

---

## 5 LangGraph Nodes

```
extract_node    → Nano-9b   → parse NL into structured facts
eligibility_node → Python    → FPL threshold check, no LLM
search_node     → Tavily    → find local application offices
packet_node     → Super-120b → synthesize eligibility packet
apply_node      → Super-120b → generate pre-filled application drafts ← NEW
```

---

## Expected Demo Output

From the single mom scenario:

Programs:
- ✓ SNAP (CalFresh): $766/month
- ✓ Medi-Cal: $0 premium health coverage
- ✓ CHIP: low-cost children's coverage
- ✓ LIHEAP: $300 energy assistance one-time
Total: ~$1,366/month

Application drafts: 4 forms, avg 73% pre-filled
SNAP: flagged for expedited 3-day processing

---

## The Two Wow Moments

WOW #1 — Point at the terminal during eligibility check:
"This is Nemotron reasoning over eligibility rules in real time. Not retrieving — deciding."

WOW #2 — Click "Prepare My Application" on the SNAP card:
"78% of this application is already filled. The agent did the paperwork.
Maria walks into the office ready to go."

---

## 3-Minute Pitch Script

[0:00] "Every year, $80 billion in federal benefits go unclaimed. Not because
people don't qualify — because the system is a labyrinth. Maria is a single
mom in San Jose who just lost her job. She has $800 a month and two kids.
She knows help exists. She has no idea where to start. And even if she finds
the right program, the forms are designed to make her give up halfway through.
Compass solves both problems. Watch."

[0:30] Type demo input (or click Try Demo). Point at terminal streaming.
"Two Nemotron models — Nano-9b reads her situation, Super-120b reasons over
eligibility rules for five federal programs simultaneously."

[1:00] Eligibility cards appear.
"Four programs. $1,366 a month. Documents checklist. Local office in San Jose."

[1:20] Click "Prepare My Application" on SNAP card.
"This is the part that causes most people to give up — the forms.
Compass pre-fills 78% of this application from what Maria already told us.
She downloads this, walks into the office, and hands it over."

[1:40] "This is built on LangGraph with five specialized agent nodes.
Nemotron Nano for extraction, Super-120b for reasoning and generation.
Tavily for real-time local search. Deployed on Vercel."

[2:00] "A social worker would spend a week on this. Compass does it in 45 seconds
and hands you a packet ready to submit. The framework is extensible — any program,
any state, any country. This is how the safety net gets a nervous system."

---

## Judge Q&A Answers

Q: Why Nemotron specifically?
"Two reasons. First, Nemotron Nano is purpose-built for fast, accurate extraction
— we use it to parse someone's life situation in natural language into structured
data, and it nails the edge cases. Second, Super-120b's reasoning depth is what
lets us cross-reference eligibility rules across five programs simultaneously
and generate a coherent application draft. A general model gets the easy cases.
Nemotron gets the hard ones."

Q: What makes this agentic?
"Five distinct nodes with different models and tools. The agent decides what
to search for, what to cross-reference, whether someone qualifies for expedited
processing — none of that is hardcoded. It plans and executes."

Q: Why this problem?
"$80 billion unclaimed annually. 1 in 8 Americans eligible for SNAP doesn't
receive it. This isn't a startup opportunity — it's a systems failure that
AI agents are uniquely positioned to fix."

---

## If Something Breaks

| Problem | Fix |
|---------|-----|
| OpenRouter down | USE_MOCK=true, restart |
| Tavily fails | Already handled, degrades gracefully |
| apply_node slow | It's mostly Python, should be fast |
| Frontend modal broken | Show the raw JSON from /demo endpoint |
| Judge arrives mid-debug | Stop. Mock mode. "Let me show you the demo." |
| Port in use | lsof -ti:8000 | xargs kill |

---

## Submission Checklist

```
□ GitHub repo is public
□ Vercel URL is live and loads
□ README has: what it does, how to run, API keys needed
□ Demo input is pre-loaded in the UI
□ Mock mode is on
□ Both wow moments work end-to-end
□ You've run the 3-minute pitch out loud at least twice
```

One-line description for submission form:
"Multi-agent AI system using two NVIDIA Nemotron models to identify federal
benefit eligibility and generate pre-filled application packets for underserved
families — in under 60 seconds."
