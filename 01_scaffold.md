# Prompt 01 — Project Scaffold

Create the full Compass project structure exactly as defined in CLAUDE.md.

## Tasks

1. Create all directories and empty __init__.py files

2. Create requirements.txt:
   ```
   langgraph>=0.2.0
   langchain-openai>=0.1.0
   openai>=1.0.0
   tavily-python>=0.3.0
   fastapi>=0.110.0
   uvicorn>=0.29.0
   python-dotenv>=1.0.0
   httpx>=0.27.0
   ```

3. Create .env.example:
   ```
   OPENROUTER_API_KEY=your_openrouter_key_here
   TAVILY_API_KEY=your_tavily_key_here
   USE_MOCK=false
   PORT=8000
   ```

4. Create agent/state.py with AgentState TypedDict:
   ```python
   from typing import TypedDict

   class AgentState(TypedDict):
       user_input: str
       extracted_facts: dict
       programs_checked: list
       eligible_programs: list
       action_steps: list
       reasoning_trace: list
       final_packet: dict
       application_drafts: dict    # pre-filled form fields per program_id
   ```

5. Create main.py with a FastAPI skeleton:
   - Import FastAPI, CORSMiddleware, StreamingResponse
   - Add CORS middleware allowing all origins
   - GET / returns {"status": "Compass is running", "version": "2.0"}
   - POST /run stub that accepts {"situation": str}
   - POST /demo stub
   - if __name__ == "__main__": uvicorn.run(...) block

## Verification

```bash
pip install -r requirements.txt
python main.py
curl http://localhost:8000/
```

Expected: {"status": "Compass is running", "version": "2.0"}

Do not proceed until this curl succeeds.
