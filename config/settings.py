import os
from dataclasses import dataclass
from dotenv import load_dotenv


load_dotenv()


@dataclass
class Settings:
    openai_api_key: str = os.getenv("api_key", "")
    openai_base_url: str = os.getenv("endpoint", "https://api.openai.com/v1")
    embedding_model: str = os.getenv("embedding_model_name", "openai/text-embedding-3-small")
    chat_model: str = os.getenv("chat_model", "openai/gpt-4o-mini")
    database_url: str = os.getenv("TIMESCALE_SERVICE_URL", "postgresql://postgres:admin@localhost:5433/test")


settings = Settings()


