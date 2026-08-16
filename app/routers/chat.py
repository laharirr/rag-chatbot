from fastapi import APIRouter
from app.schemas import ChatRequest, ChatResponse
from app.rag_chain import answer_question

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    result = answer_question(
        question=request.question,
        k=request.k,
        document_ids=request.document_ids,
    )
    return result