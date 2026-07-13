from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # API (removed api_key)
    allowed_hosts: List[str] = ["localhost", "127.0.0.1"]
    
    # TTS Paths (keep as-is from script)
    piper_path: str = r"C:\ProgramData\anaconda3\envs\TTS\Scripts\piper.exe"
    model_path: str = r"C:\Users\Administrator\source\repos\TTS\piper_fa_ganji_assets\epoch=5719-step=2609600-ganji.onnx"
    config_path: str = r"C:\Users\Administrator\source\repos\TTS\piper_fa_ganji_assets\epoch=5719-step=2609600-ganji.onnx.json"
    
    # Limits
    max_text_length: int = 500
    rate_limit_minute: int = 100
    rate_limit_burst: int = 10
    
    # Logging
    log_level: str = "INFO"
    
    # Env
    environment: str = "development"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        model_config = {"protected_namespaces": ("settings_",)}  # Suppresses the warning

settings = Settings()