
from fastapi import FastAPI, HTTPException
from pydantic import ValidationError

from .models import Conversation
from .auditor import audit_conversation

app = FastAPI(
    title="VoiceGuard AI",
    description="AI Voice Agent Safety and Invariant Verification",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "VoiceGuard AI is running",
        "status": "operational"
    }


@app.post("/audit")
def audit_call(conversation: Conversation):
    try:
        result = audit_conversation(conversation)
        return result.model_dump()
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Internal audit processing error"
        ) from exc
