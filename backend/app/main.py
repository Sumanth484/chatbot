from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.app import schemas
from backend.app.services.llm import LLMClient
from backend.app.services.log_analysis import analyze_logs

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
async def chat_endpoint(request: schemas.ChatRequest):
    try:
        client = LLMClient()
        reply = client.chat_completion(request.messages)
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
