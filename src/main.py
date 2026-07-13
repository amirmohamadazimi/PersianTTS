from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from prometheus_fastapi_instrumentator import Instrumentator

from .config import settings
from .api.routers import tts
from .utils.logging import setup_logging
from .middleware.rate_limit import redis_limiter  # Optional; fallback to in-memory
from .utils.exceptions import add_exception_handlers

# Setup logging on startup
setup_logging()

app = FastAPI(
    title="Persian TTS API",
    description="Production TTS service for Persian audio generation.",
    version="1.0.0",
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.state.limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.rate_limit_minute}/minute"])
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
# If Redis enabled: app.state.redis_limiter = redis_limiter

# Custom exceptions
add_exception_handlers(app)

# Routers
app.include_router(tts.router, prefix="/api/v1")

# Metrics
Instrumentator().instrument(app).expose(app)

# Health
@app.get("/health")
async def health():
    return {"status": "healthy", "version": "1.0.0"}

# Lifespan (cleanup if needed)
@app.on_event("startup")
async def startup():
    print("TTS API started")

@app.on_event("shutdown")
async def shutdown():
    print("TTS API shutdown")