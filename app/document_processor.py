from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import settings

def load_and_split_pdf(file_path: str, filename: str):
    """Load a PDF and split it into overlapping text chunks."""
    loader = PyPDFLoader(file_path)
    pages = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(pages)

    # Tag each chunk with source metadata so we can cite it later
    for chunk in chunks:
        chunk.metadata["source_filename"] = filename

    return chunks