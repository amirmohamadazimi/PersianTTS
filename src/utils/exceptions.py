from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

class TTSGenerationError(Exception):
    pass

async def tts_error_handler(request: Request, exc: TTSGenerationError):
    return JSONResponse(
        status_code=500,
        content={"detail": "TTS generation failed", "error": str(exc)},
    )

async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": "Validation error", "errors": exc.errors()},
    )

def add_exception_handlers(app):
    from fastapi import FastAPI
    app.add_exception_handler(TTSGenerationError, tts_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)