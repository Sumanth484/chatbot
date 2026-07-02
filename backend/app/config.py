import os
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = os.getenv("OPENAI_API_KEY")
    #base_url: str = "https://api.chatanywhere.tech/v1"
    base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4"
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8"
    }


settings = Settings()
