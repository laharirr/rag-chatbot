from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.routers import documents, chat

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Multi-Document RAG Chatbot",
    description="Ask questions across multiple PDFs using RAG",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # fine for local dev; restrict this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(chat.router)

@app.get("/")
def health_check():
    return {"status": "ok"}