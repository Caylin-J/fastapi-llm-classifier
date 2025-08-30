from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, Field
from typing import Optional
from app.config.loader import get_settings
from app.services.classifier import ClassifierService

router = APIRouter()

class ClassifyRequest(BaseModel):
    task: str = Field(..., examples=["imdb_sentiment"]) 
    text: str = Field(..., min_length=1, examples=["I loved this movie!"])

class ClassifyResponse(BaseModel):
    task: str
    label: str
    raw_output: str
    explanation: Optional[str] = None
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)

@router.post("/classify", response_model=ClassifyResponse)
async def classify(req: ClassifyRequest, x_request_id: Optional[str] = Header(default=None)):
    settings = get_settings()
    if req.task not in settings.tasks:
        raise HTTPException(status_code=400, detail=f"Unknown task '{req.task}'")

    svc = ClassifierService(settings)
    try:
        result = await svc.classify(task=req.task, text=req.text, request_id=x_request_id)
        return ClassifyResponse(**result)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception:
        raise HTTPException(status_code=500, detail="classification_failed")
