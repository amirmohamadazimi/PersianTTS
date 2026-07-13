from loguru import logger
from ..config import settings

def setup_logging():
    logger.remove()
    logger.add(
        sink="logs/app_{time:YYYY-MM-DD}.log",
        rotation="1 day",
        retention="7 days",
        level=settings.log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
        serialize=True  # JSON for structured logs
    )
    logger.info("Logging configured")