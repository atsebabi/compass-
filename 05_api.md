# Prompt 05 — Streaming FastAPI Endpoint (3 Event Types)

Implement the full `main.py`. The SSE stream now yields three distinct event types:
trace, result, and applications. The applications event is the new feature.

## Full Implementation

```python
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
import json
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Compass API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "hint": "Set USE_MOCK=true and restart"}
    )

@app.on_event("startup")
async def startup_check():
    missing = []
    if not os.getenv("OPENROUTER_API_KEY"):
        missing.append("OPENROUTER_API_KEY")
    if not os.getenv("TAVILY_API_KEY"):
        missing.append("TAVILY_API_KEY")
    if missing:
        print(f"WARNING: Missing API keys: {', '.join(missing)}")
        print("Consider setting USE_MOCK=true")
    else:
        print("All API keys present")
    mock = os.getenv("USE_MOCK", "false")
    print(f"Mock mode: {mock}")
    print("Compass v2 is ready")
```

## Models

```python
class SituationRequest(BaseModel):
    situation: str
```

## GET /

```python
@app.get("/")
async def health():
    return {
        "status": "Compass is running",
        "version": "2.0",
        "features": ["eligibility", "local_search", "application_drafts"],
        "models": ["nemotron-nano-9b-v2", "nemotron-super-120b-a12b"],
        "mock_mode": os.getenv("USE_MOCK", "false").lower() == "true"
    }
```

## POST /run — Main Streaming Endpoint

```python
DEMO_SITUATION = (
    "I'm a 34-year-old single mom in San Jose with 2 kids ages 4 and 7. "
    "I just lost my warehouse job. My only income is $800/month from gig work."
)

@app.post("/run")
async def run_agent(request: SituationRequest):
    use_mock = os.getenv("USE_MOCK", "false").lower() == "true"

    async def generate():
        try:
            if use_mock:
                from agent.mock import get_mock_stream
                async for event in get_mock_stream():
                    yield f"data: {json.dumps(event)}\n\n"
                return

            from agent.graph import compass_graph

            initial_state = {
                "user_input": request.situation,
                "extracted_facts": {},
                "programs_checked": [],
                "eligible_programs": [],
                "action_steps": [],
                "reasoning_trace": [],
                "final_packet": {},
                "application_drafts": {},
            }

            sent_trace_count = 0

            async for chunk in compass_graph.astream(initial_state):
                for node_name, node_state in chunk.items():

                    # Stream new reasoning trace lines
                    if "reasoning_trace" in node_state:
                        new_lines = node_state["reasoning_trace"][sent_trace_count:]
                        for line in new_lines:
                            yield f"data: {json.dumps({'type': 'trace', 'text': line})}\n\n"
                            await asyncio.sleep(0.08)
                        sent_trace_count = len(node_state["reasoning_trace"])

                    # Send eligibility packet after packet_node
                    if node_name == "packet" and "final_packet" in node_state:
                        packet = node_state["final_packet"]
                        eligible = node_state.get("eligible_programs", [])
                        yield f"data: {json.dumps({'type': 'result', 'packet': packet, 'eligible_programs': eligible})}\n\n"

                    # Send application drafts after apply_node
                    if node_name == "apply" and "application_drafts" in node_state:
                        drafts = node_state["application_drafts"]
                        yield f"data: {json.dumps({'type': 'applications', 'drafts': drafts})}\n\n"

            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        }
    )


@app.post("/demo")
async def run_demo():
    return await run_agent(SituationRequest(situation=DEMO_SITUATION))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
```

## Verification

```bash
# Start server in mock mode
USE_MOCK=true python main.py &
sleep 2

# Health check
curl http://localhost:8000/
# Expect: version 2.0, features list, models list

# Streaming test — watch for all 3 event types
curl -N -X POST http://localhost:8000/demo \
  -H "Content-Type: application/json" | grep "^data:" | head -25

# You should see:
# data: {"type": "trace", "text": "Analyzing your situation..."}
# ... more trace lines ...
# data: {"type": "result", "packet": {...}}
# data: {"type": "applications", "drafts": {...}}
# data: {"type": "done"}
```

All three event types must appear in the output before proceeding to Prompt 06.
