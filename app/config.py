from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GEMINI_API_KEY: str
    PORT: int = 8000
    
    FAST_MODEL_DEFAULT: str = "gemini-2.5-flash"     # Best for fast mode
    DEEP_MODEL_DEFAULT: str = "gemini-2.5-pro"       # Best for deep mode

    class Config:
        env_file = ".env"
        extra = "allow"


settings = Settings()
