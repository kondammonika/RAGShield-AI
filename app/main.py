from fastapi import FastAPI

from app.api.chat import router as chat_router

from app.api.documents import router as documents_router


app = FastAPI(
    title="RAGShield AI",
    description="Enterprise GenAI Reliability and Quality Engineering Platform",
    version="1.0.0"
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "RAGShield AI"
    }


app.include_router(documents_router)

app.include_router(chat_router)

