import os, shutil
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Document
from app.schemas import DocumentResponse
from app.document_processor import load_and_split_pdf
from app.vector_store import add_documents_to_store

router = APIRouter(prefix="/documents", tags=["documents"])
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    doc = Document(filename=file.filename, status="processing")
    db.add(doc)
    db.commit()
    db.refresh(doc)

    try:
        chunks = load_and_split_pdf(file_path, file.filename)
        add_documents_to_store(chunks, document_id=doc.id)
        doc.status = "indexed"
        doc.chunk_count = len(chunks)
    except Exception as e:
        doc.status = "failed"
        db.commit()
        raise HTTPException(500, f"Indexing failed: {e}")

    db.commit()
    db.refresh(doc)
    os.remove(file_path)
    return doc

@router.get("/", response_model=list[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    return db.query(Document).all()

@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(404, "Document not found")
    db.delete(doc)
    db.commit()
    return {"detail": "Document metadata deleted"}
    # Note: for production, also delete the doc's vectors from the
    # embedding store using a filtered delete on document_id.