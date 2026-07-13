from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, validator
from typing import Optional
from fastapi.responses import Response
from ...core.tts import generate_tts_audio  # Corrected: ... to reach src/core from src/api/routers
from ...config import settings
from ...utils.logging import logger

router = APIRouter()

class TTSRequest(BaseModel):
    text: str = Field(..., max_length=settings.max_text_length, description="Persian text to synthesize")
    speed: Optional[float] = Field(1.0, ge=0.5, le=2.0, description="Speech speed (>1 faster)")

    @validator('text')
    def validate_text(cls, v):
        if not v.strip():
            raise ValueError('Text cannot be empty')
        return v.strip()

@router.post("/synthesize", response_class=Response)
async def synthesize_speech(request: TTSRequest):  # No auth dep
    """
    Synthesize Persian text to WAV audio.
    - Input: JSON with 'text' (str) and optional 'speed' (float, default 1.0).
    - Output: Raw WAV audio bytes (streamable).
    - Robustness: Path checks, timeouts, error handling.
    - Performance: ~0.5-2s latency per call.
    """
    logger.info(f"TTS request: text_len={len(request.text)}, speed={request.speed}")
    try:
        audio_bytes = generate_tts_audio(request.text, request.speed)
        logger.info(f"TTS success: {len(audio_bytes)} bytes generated")
        return Response(
            content=audio_bytes,
            media_type="audio/wav",
            headers={"Content-Length": str(len(audio_bytes))}
        )
    except Exception as e:
        logger.error(f"TTS failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")