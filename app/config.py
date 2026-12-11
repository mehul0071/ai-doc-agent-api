from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_api_key: str
    LLM_MODEL: str = ""
    EMBEDDING_MODEL: str = ""

    UPLOAD_DIR: Path = Path("data/uploads")
    CHROMA_DIR: Path = Path("data/chroma_db")

    CHUNK_SIZE: int = 800
    CHUNK_OVERLAP: int = 150

    TOP_K: int = 5
    MAX_COSINE_DISTANCE: float = 0.72

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.CHROMA_DIR.mkdir(parents=True, exist_ok=True)