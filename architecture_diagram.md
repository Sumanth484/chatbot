# DevOps Log Analyzer - Architecture Diagram

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          STREAMLIT UI (Frontend)                            │
│                    http://localhost:8501                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                      frontend/app.py                                 │  │
│  │                                                                      │  │
│  │  ┌────────────────────┐      ┌────────────────────────────────┐    │  │
│  │  │   Chat Mode         │      │    Log Analyzer Mode         │    │  │
│  │  │                     │      │                              │    │  │
│  │  │ • Text input area   │      │ • Logs text area             │    │  │
│  │  │ • Send button       │      │ • Context (optional)         │    │  │
│  │  │ • Chat history      │      │ • Analyze logs button        │    │  │
│  │  │ • Display messages  │      │ • Display analysis results   │    │  │
│  │  └────────────────────┘      └────────────────────────────────┘    │  │
│  │                                                                      │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                  ↑ httpx                                    │
│                                  ↓ (REST API)                              │
└─────────────────────────────────────────────────────────────────────────────┘
              │                                              │
              │ POST /chat                                  │ POST /analyze-logs
              │ POST /chat-with-logs                        │
              │ GET /health                                 │
              │                                              │
              ▼                                              ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    FASTAPI BACKEND (Application)                            │
│              uvicorn backend.app.main:app --port 8000                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌────────────────────────────────────────────────────────────────────┐   │
│  │                    backend/app/main.py                             │   │
│  │                                                                    │   │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐   │   │
│  │  │  GET /health     │  │  POST /chat      │  │ POST /analyze│   │   │
│  │  │  → {status:ok}   │  │  Endpoint        │  │ -logs        │   │   │
│  │  │                  │  │                  │  │ Endpoint     │   │   │
│  │  │  Returns health  │  │ Accepts:         │  │              │   │   │
│  │  │  status          │  │ • messages []    │  │ Accepts:     │   │   │
│  │  │                  │  │                  │  │ • logs (str) │   │   │
│  │  │                  │  │ Returns:         │  │ • context    │   │   │
│  │  │                  │  │ • reply (str)    │  │ (optional)   │   │   │
│  │  │                  │  │                  │  │              │   │   │
│  │  │                  │  │ Calls:           │  │ Returns:     │   │   │
│  │  │                  │  │ LLMClient()      │  │ • summary    │   │   │
│  │  │                  │  │ .chat_completion │  │ • root_cause │   │   │
│  │  │                  │  │                  │  │ • remediation│   │   │
│  │  │                  │  │ Calls:           │  │ • next_steps │   │   │
│  │  │                  │  │ analyze_logs()   │  │              │   │   │
│  │  └──────────────────┘  └──────────────────┘  └──────────────┘   │   │
│  │                           ▼                         ▼             │   │
│  │                   ┌─────────────────────┐  ┌──────────────────┐  │   │
│  │                   │   LLMClient()       │  │ analyze_logs()   │  │   │
│  │                   │   (llm.py)          │  │ (log_analysis.py)│  │   │
│  │                   │                     │  │                  │  │   │
│  │                   │ • Creates OpenAI    │  │ • Builds prompt  │  │   │
│  │                   │   client with API   │  │   from logs &    │  │   │
│  │                   │   key               │  │   context        │  │   │
│  │                   │                     │  │                  │  │   │
│  │                   │ • Calls OpenAI      │  │ • Creates system │  │   │
│  │                   │   chat.completions  │  │   message        │  │   │
│  │                   │   API               │  │                  │  │   │
│  │                   │                     │  │ • Calls LLMClient│  │   │
│  │                   │ • Returns response  │  │   .chat_completion
│  │                   │   content as string │  │                  │  │   │
│  │                   └─────────────────────┘  │ • Parses response│  │   │
│  │                           ▲                │   into sections  │  │   │
│  │                           │                │                  │  │   │
│  │                           │ requests       │ • Returns dict   │  │   │
│  │                           │ to OpenAI      │   with structured│  │   │
│  │                           │ API            │   response       │  │   │
│  │                           │                └──────────────────┘  │   │
│  └────────────────────────────────────────────────────────────────────┘   │
│                                  ▲                                         │
│                                  │                                         │
│                     OpenAI API Key (settings)                              │
│                  Configuration (backend/app/config.py)                    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                  │
                                  │ HTTPS
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         OPENAI LLM (External)                               │
│         https://api.chatanywhere.tech/v1 (or api.openai.com/v1)            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  • Model: gpt-4 (or gpt-4.1)                                               │
│  • Receives chat completion requests with:                                 │
│    - messages: [system, user/assistant messages]                           │
│    - temperature: 0.2 (low randomness)                                     │
│    - max_tokens: 800                                                       │
│                                                                             │
│  • Returns JSON response with:                                             │
│    - choices[0].message.content: The generated text response               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Request Flow Diagrams

### 1. Chat Mode Flow

```
┌──────────────┐
│ User Input   │
│ (text area)  │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Streamlit: User clicks "Send"                │
│ • Adds message to session_state.chat_history │
│ • Prepares payload with messages             │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ HTTP POST /chat                              │
│ Endpoint: backend/app/main.py::chat_endpoint│
│ Headers: JSON                                │
│ Body: {                                      │
│   "messages": [                              │
│     {                                        │
│       "role": "user",                        │
│       "content": "user text"                 │
│     }                                        │
│   ]                                          │
│ }                                            │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Backend: chat_endpoint()                     │
│ • Extracts messages from request             │
│ • Creates LLMClient instance                 │
│ • Calls client.chat_completion(messages)    │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ LLMClient.chat_completion()                  │
│ • Converts Pydantic models to dict           │
│ • Calls openai.chat.completions.create()    │
│   with:                                      │
│   - model: "gpt-4"                           │
│   - messages: payload                        │
│   - temperature: 0.2                         │
│   - max_tokens: 800                          │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ OpenAI API (gpt-4)                           │
│ • Processes chat completion request          │
│ • Generates response using LLM               │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ LLMClient: Parse Response                    │
│ • Extracts response.choices[0].message.      │
│   content                                    │
│ • Strips whitespace                          │
│ • Returns assistant_text string              │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Backend: Return ChatResponse                 │
│ Schema: {                                    │
│   "reply": "assistant response"              │
│ }                                            │
│ Status: 200 OK                               │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Streamlit: Receive Response                  │
│ • Parses JSON response                       │
│ • Extracts reply text                        │
│ • Adds {"role": "assistant", "content":      │
│   reply} to chat_history                     │
│ • Re-renders chat messages                   │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────┐
│ Display in   │
│ Streamlit UI │
│ **Assistant**│
│ : [response] │
└──────────────┘
```

### 2. Log Analyzer Mode Flow

```
┌──────────────────────┐
│ Paste logs in text   │
│ area (required)      │
│ + Optional context   │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Streamlit: User clicks "Analyze logs"        │
│ • Validates logs are not empty               │
│ • Prepares payload with logs & context       │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ HTTP POST /analyze-logs                      │
│ Endpoint: backend/app/main.py::              │
│           analyze_logs_endpoint              │
│ Headers: JSON                                │
│ Body: {                                      │
│   "logs": "system logs text",                │
│   "context": "optional context"              │
│ }                                            │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Backend: analyze_logs_endpoint()             │
│ • Extracts logs & context                    │
│ • Calls analyze_logs(logs, context)          │
│   from log_analysis.py                       │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ analyze_logs() Function                      │
│ (backend/app/services/log_analysis.py)       │
│                                              │
│ 1. build_log_analysis_prompt()               │
│    • Creates system message:                 │
│      "You are a helpful DevOps assistant"    │
│    • Appends context if provided             │
│    • Adds logs                               │
│    • Adds analysis format instructions:      │
│      Summary, Root cause, Remediation,       │
│      Next steps                              │
│                                              │
│ 2. Create message list:                      │
│    [                                         │
│      {role: system, content: ...},           │
│      {role: user, content: prompt}           │
│    ]                                         │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ LLMClient.chat_completion(messages)          │
│ • Converts to dict                           │
│ • Calls OpenAI API with instructions         │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ OpenAI API (gpt-4)                           │
│ • Analyzes logs with context                 │
│ • Generates structured analysis response     │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ LLMClient: Return Response Text              │
│ • Example format:                            │
│   "1. Summary: ..."                          │
│   "2. Root cause: ..."                       │
│   "3. Remediation: ..."                      │
│   "4. Next steps: ..."                       │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Parse Structured Response                    │
│ • Loop through lines                         │
│ • Detect section headers (1./Summary, etc)   │
│ • Extract text for each section              │
│ • Populate:                                  │
│   - summary                                  │
│   - root_cause                               │
│   - remediation                              │
│   - next_steps                               │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Backend: Return LogAnalysisResponse          │
│ Schema: {                                    │
│   "summary": "...",                          │
│   "root_cause": "...",                       │
│   "remediation": "...",                      │
│   "next_steps": "..."                        │
│ }                                            │
│ Status: 200 OK                               │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────────────┐
│ Streamlit: Receive Response                  │
│ • Parses JSON response                       │
│ • Extracts all analysis sections             │
└──────┬───────────────────────────────────────┘
       │
       ▼
┌──────────────┐
│ Display in   │
│ Streamlit UI │
│ (4 sections) │
│ • Summary    │
│ • Root cause │
│ • Remediation│
│ • Next steps │
└──────────────┘
```

---

## API Endpoints Summary

| Endpoint          | Method | Purpose                | Request Schema                                  | Response Schema                                                      |
| ----------------- | ------ | ---------------------- | ----------------------------------------------- | -------------------------------------------------------------------- |
| `/health`         | GET    | Health check           | None                                            | `{"status": "ok"}`                                                   |
| `/chat`           | POST   | Chat completion        | `ChatRequest` {messages: [ChatMessage]}         | `ChatResponse` {reply: str}                                          |
| `/analyze-logs`   | POST   | Log analysis           | `LogAnalysisRequest` {logs: str, context?: str} | `LogAnalysisResponse` {summary, root_cause, remediation, next_steps} |
| `/chat-with-logs` | POST   | Chat with log analysis | `LogAnalysisRequest` {logs: str, context?: str} | `{analysis: dict}`                                                   |

---

## Data Schemas

```
ChatMessage:
  ├── role: str (system/user/assistant)
  └── content: str

ChatRequest:
  └── messages: List[ChatMessage]

ChatResponse:
  └── reply: str

LogAnalysisRequest:
  ├── logs: str (required, min_length=1)
  └── context: Optional[str]

LogAnalysisResponse:
  ├── summary: str
  ├── root_cause: str
  ├── remediation: str
  └── next_steps: str
```

---

## Environment & Configuration

**File: `.env`**

```
OPENAI_API_KEY=sk-...
BACKEND_URL=http://127.0.0.1:8000  (for frontend)
```

**File: `backend/app/config.py`**

```python
Settings:
  ├── openai_api_key: str (from .env)
  ├── base_url: str = "https://api.chatanywhere.tech/v1"
  ├── openai_model: str = "gpt-4"
  ├── backend_host: str = "127.0.0.1"
  └── backend_port: int = 8000
```

---

## Key Features & Flow Characteristics

### Chat Mode

- **Interactive**: Maintains conversation history in Streamlit session state
- **Real-time**: Returns assistant responses as they are received from OpenAI
- **Temperature**: 0.2 (low randomness, more deterministic)
- **Max tokens**: 800 per response
- **Timeout**: 120 seconds

### Log Analyzer Mode

- **Structured**: Forces analysis into 4 sections (Summary, Root Cause, Remediation, Next Steps)
- **Context-aware**: Accepts optional environment context
- **Intelligent parsing**: Parses LLM response to extract structured sections
- **Fallback**: If parsing fails, returns full LLM response as summary
- **Timeout**: 160 seconds

### CORS Policy

- All origins allowed (`allow_origins=["*"]`)
- Allows credentials, all methods, all headers

---

## Technology Stack

| Layer       | Technology                   | Version |
| ----------- | ---------------------------- | ------- |
| Frontend    | Streamlit                    | Latest  |
| HTTP Client | httpx                        | Latest  |
| Backend     | FastAPI                      | Latest  |
| Server      | Uvicorn                      | Latest  |
| LLM API     | OpenAI (gpt-4)               | v1      |
| Config      | Pydantic + Pydantic Settings | v2      |
| Logging     | Loguru                       | Latest  |

---

## Deployment Notes

**Frontend (Streamlit)**

```bash
streamlit run frontend/app.py
# Runs on: http://localhost:8501
```

**Backend (FastAPI + Uvicorn)**

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
# Runs on: http://0.0.0.0:8000
# Docs: http://0.0.0.0:8000/docs (OpenAPI/Swagger)
```

---

## Security Considerations (MVP)

⚠️ **Current Limitations:**

- No authentication/authorization
- No rate limiting
- CORS wide open (`*`)
- API keys stored in `.env` (not committed)
- No multiuser support
- All users share same backend instance

---

## Error Handling

- **Frontend**: Catches HTTP errors (status_code != 200) and displays error messages with status code and response text
- **Backend**: Wrapped in try-catch; returns `HTTPException(500, detail=str(e))` on failure
- **LLM**: Any OpenAI API errors propagate up as exceptions

---

## Example Request/Response Flow

### Chat Example

```
Request:
POST /chat HTTP/1.1
Content-Type: application/json

{
  "messages": [
    {
      "role": "user",
      "content": "How do I debug a segmentation fault?"
    }
  ]
}

Response:
HTTP/1.1 200 OK
Content-Type: application/json

{
  "reply": "To debug a segmentation fault, follow these steps: 1. Enable core dumps... 2. Use a debugger like gdb... 3. Analyze the stack trace..."
}
```

### Log Analysis Example

```
Request:
POST /analyze-logs HTTP/1.1
Content-Type: application/json

{
  "logs": "2025-01-15 10:23:45 ERROR nginx segfault...",
  "context": "Production nginx service"
}

Response:
HTTP/1.1 200 OK
Content-Type: application/json

{
  "summary": "The nginx service crashed due to a segmentation fault.",
  "root_cause": "Memory corruption in the nginx module configuration.",
  "remediation": "Restart nginx and check for available patches.",
  "next_steps": "Monitor service health and implement better error handling."
}
```
