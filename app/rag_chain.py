from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.config import settings
from app.vector_store import similarity_search

llm = ChatGoogleGenerativeAI(
    model=settings.llm_model,
    google_api_key=settings.google_api_key,
    temperature=0.2,
)

PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a helpful assistant that answers questions using ONLY the "
     "provided context from the user's documents. If the answer isn't in "
     "the context, say you don't know — don't make things up. "
     "Cite which document each fact comes from when possible.\n\n"
     "Context:\n{context}"),
    ("human", "{question}"),
])

def format_docs(docs):
    return "\n\n".join(
        f"[Source: {d.metadata.get('source_filename', 'unknown')}]\n{d.page_content}"
        for d in docs
    )

def answer_question(question: str, k: int = 4, document_ids: list[int] | None = None):
    docs = similarity_search(question, k=k, document_ids=document_ids)

    if not docs:
        return {
            "answer": "I couldn't find anything relevant in your documents.",
            "sources": [],
        }

    context = format_docs(docs)
    chain = PROMPT | llm | StrOutputParser()
    answer = chain.invoke({"context": context, "question": question})

    sources = [
        {
            "content": d.page_content[:300],
            "filename": d.metadata.get("source_filename", "unknown"),
            "page": d.metadata.get("page"),
        }
        for d in docs
    ]
    return {"answer": answer, "sources": sources}