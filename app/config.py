from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env",extra="ignore")
    replicate_api_key: str 
    llm_model:str
    database_url: str
    checkpoint_db: str
    refund_limit_rupee: int = 500

@lru_cache()
def get_settings() -> Settings:
    return Settings()