from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.generator import test_ai_connection

router = APIRouter()


class TestConnectionRequest(BaseModel):
    provider: str = Field(..., description="AI Provider: 'gemini' or 'openai'")
    api_key: str = Field(..., description="User's API Key")
    model: Optional[str] = Field(None, description="Optional model identifier")


class TestConnectionResponse(BaseModel):
    success: bool
    provider: str
    model: str
    message: str


@router.post("/ai/test-connection", response_model=TestConnectionResponse)
async def api_test_connection(payload: TestConnectionRequest):
    provider = payload.provider.strip().lower()
    api_key = payload.api_key.strip()
    model = payload.model.strip() if payload.model else None

    if not api_key:
        raise HTTPException(status_code=400, detail="API Key is required.")

    if provider not in ("gemini", "openai"):
        raise HTTPException(status_code=400, detail="Provider must be 'gemini' or 'openai'.")

    result = await test_ai_connection(provider=provider, api_key=api_key, model=model)
    return result
