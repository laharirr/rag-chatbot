from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_postgres import PGVector
from app.config import settings

embeddings = GoogleGenerativeAIEmbeddings(
    model=settings.embedding_model,
    google_api_key=settings.google_api_key,
)

def get_vector_store():
    return PGVector(
        embeddings=embeddings,
        collection_name=settings.collection_name,
        connection=settings.database_url,
        use_jsonb=True,
    )

def add_documents_to_store(chunks, document_id: int):
    store = get_vector_store()
    for chunk in chunks:
        chunk.metadata["document_id"] = document_id
    ids = store.add_documents(chunks)
    return ids

def similarity_search(query: str, k: int = 4, document_ids: list[int] | None = None):
    store = get_vector_store()
    filter_dict = {"document_id": {"$in": document_ids}} if document_ids else None
    results = store.similarity_search(query, k=k, filter=filter_dict)
    return results