# DevOps Log Analyzer Chat (Streamlit + FastAPI + OpenAI gpt-4.1)

## Setup

1. Create virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.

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
