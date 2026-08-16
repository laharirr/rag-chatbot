from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    google_api_key: str
    embedding_model: str = "models/embedding-001"
    llm_model: str = "gemini-1.5-flash"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    collection_name: str = "rag_documents"

    class Config:
        env_file = ".env"

settings = Settings()