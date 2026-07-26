from pydantic_settings import BaseSettings


class Settings(BaseSettings):

    LLM_PROVIDER: str = "openai"

    API_KEY: str = ""

    BASE_URL: str | None = None

    MODEL_NAME: str = "gpt-4.1-mini"

    EMBEDDING_MODEL: str = "text-embedding-3-small"

    class Config:
        env_file = ".env"


settings = Settings()
