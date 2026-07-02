from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from backend.app import schemas
from backend.app.services.llm import LLMClient
from backend.app.services.log_analysis import analyze_logs
from backend.app.services.pdf_extractor import extract_text_from_pdf_bytes
import json

app = FastAPI(title="DevOps Log Analyzer Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"]
    ,
    allow_credentials=True,
    allow_methods=["*"]
    ,
    allow_headers=["*"]
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/chat", response_model=schemas.ChatResponse)
async def chat_endpoint(request: Request, file: UploadFile | None = File(None), messages: str | None = Form(None)):
    """Accept either JSON body (application/json) with {messages: [...]}
    or multipart/form-data with a `messages` JSON string form field and optional `file`.
    If a PDF `file` is provided, its extracted text will be appended as context.
    """
    try:
        # Determine incoming messages
        content_type = request.headers.get("content-type", "")
        if content_type.startswith("application/json"):
            body = await request.json()
            incoming = body.get("messages", [])
        else:
            # messages is expected to be a JSON string when sent as form-data
            if messages:
                try:
                    incoming = json.loads(messages)
                except Exception:
                    incoming = []
            else:
                incoming = []

        # Convert incoming dicts to ChatMessage models
        msg_objs = []
        for m in incoming:
            if isinstance(m, dict):
                msg_objs.append(schemas.ChatMessage(**m))
            else:
                # assume already deserialized
                msg_objs.append(schemas.ChatMessage(**m))

        # If file uploaded and is a PDF, extract text and add as system context
        if file is not None:
            data = await file.read()
            filename = getattr(file, "filename", "uploaded_file")
            if filename and filename.lower().endswith(".pdf"):
                try:
                    extracted = extract_text_from_pdf_bytes(data)
                    if extracted.strip():
                        context_msg = schemas.ChatMessage(role="system", content=f"Context from uploaded file ({filename}):\n{extracted}")
                        # Prepend system context so the assistant sees it first
                        msg_objs.insert(0, context_msg)
                except Exception as e:
                    # log and continue without file context
                    pass

        client = LLMClient()
        reply = client.chat_completion(msg_objs)
        return schemas.ChatResponse(reply=reply)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze-logs", response_model=schemas.LogAnalysisResponse)
async def analyze_logs_endpoint(request: schemas.LogAnalysisRequest):
    try:
        result = analyze_logs(request.logs, context=request.context)
        return schemas.LogAnalysisResponse(
            summary=result.get("summary", ""),
            root_cause=result.get("root_cause", ""),
            remediation=result.get("remediation", ""),
            next_steps=result.get("next_steps", ""),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat-with-logs")
async def chat_with_logs(request: schemas.LogAnalysisRequest):
    try:
        analysis = analyze_logs(request.logs, context=request.context)
        return {
            "analysis": analysis
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
