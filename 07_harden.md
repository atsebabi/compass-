# Prompt 07 — Harden and End-to-End Test

Harden the full Compass application for live demo conditions.
The goal: it must be impossible for this app to show an unhandled error to a judge.

## Task 1 — Defensive error handling

Add try/except to every function in `agent/tools.py` and `agent/graph.py`.

Rules:
- Every LLM call gets a try/except. On failure, log the error and return a safe default.
- Every Tavily call gets a try/except. On failure, return `{"search_successful": False}`.
- No unhandled exception should ever bubble up to the FastAPI endpoint.
- The FastAPI endpoint already has a top-level try/except — verify it's still there.

Add this global error handler to `main.py`:
```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "hint": "Try enabling USE_MOCK=true mode"}
    )
```

## Task 2 — Model fallback chain

In `agent/tools.py`, add a fallback model chain to both LLM calls (extract_facts and generate_packet):

```python
MODELS = [
    "nvidia/nemotron-super-120b-a12b",
    "nvidia/llama-3.1-nemotron-70b-instruct",
]

def call_llm(messages: list, temperature: float = 0.1) -> str:
    """Try models in order, return first successful response."""
    for model in MODELS:
        try:
            response = llm.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=2000,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Model {model} failed: {e}, trying next...")
            continue
    raise Exception("All models failed")
```

## Task 3 — Startup check

Add a startup event to `main.py` that verifies API keys are present:

```python
@app.on_event("startup")
async def startup_check():
    missing = []
    if not os.getenv("OPENROUTER_API_KEY"):
        missing.append("OPENROUTER_API_KEY")
    if not os.getenv("TAVILY_API_KEY"):
        missing.append("TAVILY_API_KEY")

    if missing:
        print(f"⚠️  WARNING: Missing API keys: {', '.join(missing)}")
        print("⚠️  Consider setting USE_MOCK=true for demo safety")
    else:
        print("✓ All API keys present")
        mock = os.getenv("USE_MOCK", "false")
        print(f"✓ Mock mode: {mock}")
        print("✓ Compass is ready")
```

## Task 4 — Full end-to-end test

Run both live and mock mode with the exact demo input. Fix any failures.

```bash
# Test 1: Mock mode (must always work)
USE_MOCK=true python main.py &
sleep 2
curl -s -N -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"situation": "I am a 34-year-old single mom in San Jose with 2 kids ages 4 and 7. I just lost my warehouse job. My only income is $800/month from gig work."}' \
  | head -30
kill %1

# Test 2: Live mode (fix errors but don't block on this)
python main.py &
sleep 2
curl -s -N -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"situation": "I am a 34-year-old single mom in San Jose with 2 kids ages 4 and 7. I just lost my warehouse job. My only income is $800/month from gig work."}' \
  | head -30
kill %1
```

## Task 5 — Demo prep script

Create `demo.sh` in the project root:

```bash
#!/bin/bash
echo "🧭 Starting Compass..."
echo ""

# Check for mock mode flag
if [ "$1" = "--mock" ]; then
  echo "⚡ Running in MOCK mode (demo-safe)"
  export USE_MOCK=true
else
  echo "🌐 Running in LIVE mode"
  export USE_MOCK=false
fi

echo ""
echo "API:      http://localhost:8000"
echo "Docs:     http://localhost:8000/docs"
echo "Health:   http://localhost:8000/"
echo ""
echo "Demo input ready:"
echo '  "I'"'"'m a 34-year-old single mom in San Jose with 2 kids'
echo '   ages 4 and 7. I just lost my warehouse job.'
echo '   My only income is \$800/month from gig work."'
echo ""
echo "Press Ctrl+C to stop"
echo "================================"

python main.py
```

```bash
chmod +x demo.sh
```

## Checklist before the hackathon

Run through this in order. Every item must pass.

```
□ ./demo.sh --mock      → server starts, no errors
□ curl localhost:8000/  → {"status": "Compass is running", ...}
□ curl -N POST /demo    → 15 trace lines stream, then result packet
□ Total mock runtime    → should be 8-10 seconds (not instant, not slow)
□ ./demo.sh             → live mode starts (API keys loaded)
□ curl -N POST /demo    → live trace streams (may be slower, that's fine)
□ Live eligible count   → at least 3 programs for the demo input
□ kill server, restart  → instant restart, no zombie processes
□ Frontend connected    → v0 UI shows trace + cards for the demo input
```

If any live mode test fails: set USE_MOCK=true and move on. Do not debug API issues
during the hackathon. Mock mode is your answer. Ship it.
