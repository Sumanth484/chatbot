# DevOps Log Analyzer Chat (Streamlit + FastAPI + OpenAI gpt-4.1)

## Setup

## Install Python

1. Create virtual environment and install dependencies:

```bash
python -m venv .venv / uv venv
source .venv/bin/activate
uv pip install -r requirements.txt / pip install -r requirements.txt
```

2. set `OPENAI_API_KEY`.

3. Start backend:

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

4. Start frontend:

```bash
streamlit run frontend/app.py
```

5. Use the Streamlit UI to chat and analyze logs.

## Notes

- No multiuser or auth in MVP.
- Model configured as `gpt-4.1` by default.
- `backends` uses OpenAI API via `openai` Python package.
