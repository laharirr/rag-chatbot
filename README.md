# The Reading Room — Multi-Document RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot that answers questions from multiple PDF documents. Upload PDFs, and ask natural-language questions — answers are generated only from what's actually in your documents, with the source passage cited alongside every response.

Built with FastAPI, LangChain, PostgreSQL + pgvector, and Google Gemini, fully containerized with Docker Compose, and paired with a custom frontend.

## Features

- **Multi-document upload** — index any number of PDFs for retrieval
- **Semantic search** — finds relevant passages by meaning, not just keyword matching
- **Grounded answers** — the LLM is instructed to answer only from retrieved context, and says so when it can't find something
- **Source citations** — every answer links back to the exact passage and file it came from
- **Fully containerized** — one command spins up the database and API together
- **Custom UI** — a document-catalog-themed frontend for uploading files and chatting

## Architecture

```
PDF upload → text extraction → chunking → embeddings → pgvector storage
                                                              ↓
User question → embed query → similarity search → retrieve top-k chunks
                                                              ↓
                                    chunks + question → Gemini → grounded answer
```

## Tech Stack

| Layer | Technology |
|---|---|
| API | FastAPI |
| RAG orchestration | LangChain |
| Vector storage | PostgreSQL + pgvector |
| Embeddings & LLM | Google Gemini (`gemini-embedding-001`, `gemini-flash-latest`) |
| PDF processing | pypdf |
| Containerization | Docker, Docker Compose |
| Frontend | Vanilla HTML/CSS/JS |

## Project Structure

```
rag-chatbot/
├── app/
│   ├── main.py                 # FastAPI app entrypoint + CORS
│   ├── config.py                # Environment/settings management
│   ├── database.py              # SQLAlchemy engine & session
│   ├── models.py                # Document ORM model
│   ├── schemas.py               # Pydantic request/response schemas
│   ├── document_processor.py    # PDF loading + chunking
│   ├── vector_store.py          # Embeddings + pgvector operations
│   ├── rag_chain.py             # Retrieval + LLM answer generation
│   └── routers/
│       ├── documents.py         # Upload / list / delete endpoints
│       └── chat.py              # Question-answering endpoint
├── frontend/
│   └── index.html               # Standalone chat UI
├── uploads/                     # Temp storage during PDF processing
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Getting Started

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- A free [Google Gemini API key](https://aistudio.google.com/apikey)

### Setup

1. **Clone the repo**
   ```bash
   git clone https://github.com/laharirr/rag-chatbot.git
   cd rag-chatbot
   ```

2. **Create your `.env` file**
   ```bash
   cp .env.example .env
   ```
   Then open `.env` and add your real Gemini API key:
   ```
   GOOGLE_API_KEY=your-real-key-here
   ```

3. **Start everything**
   ```bash
   docker compose up --build
   ```
   This builds the API image and starts both the PostgreSQL (with pgvector) and FastAPI containers together.

4. **Enable the pgvector extension** (first run only)
   ```bash
   docker compose exec db psql -U raguser -d ragdb -c "CREATE EXTENSION IF NOT EXISTS vector;"
   ```

5. **Open the app**
   - API docs (Swagger): [http://localhost:8000/docs](http://localhost:8000/docs)
   - Frontend: open `frontend/index.html` directly in your browser

## Usage

1. Upload a PDF through the frontend (or `POST /documents/upload`)
2. Wait for it to show as **Catalogued**
3. Ask a question in natural language
4. The answer appears with clickable source citations showing exactly which passage it came from

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/documents/upload` | Upload and index a PDF |
| `GET` | `/documents/` | List all indexed documents |
| `DELETE` | `/documents/{id}` | Remove a document's metadata |
| `POST` | `/chat/` | Ask a question, optionally scoped to specific `document_ids` |

Full interactive documentation is available at `/docs` once the server is running.

## Environment Variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `GOOGLE_API_KEY` | Gemini API key |
| `EMBEDDING_MODEL` | Gemini embedding model (default: `models/gemini-embedding-001`) |
| `LLM_MODEL` | Gemini chat model (default: `models/gemini-flash-latest`) |
| `CHUNK_SIZE` | Characters per text chunk (default: `1000`) |
| `CHUNK_OVERLAP` | Overlap between chunks (default: `200`) |
| `COLLECTION_NAME` | pgvector collection name (default: `rag_documents`) |

## Notes

- Model names are pinned to Gemini's `-latest` aliases where possible to reduce breakage as Google deprecates specific dated model versions.
- The system prompt instructs the LLM to answer only from retrieved context and explicitly say when it can't find relevant information, rather than guessing.

## License

This project is for educational/portfolio purposes.
