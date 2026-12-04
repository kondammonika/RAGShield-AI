import uuid

import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.rag.qa import answer_question
from app.llm.ollama_client import OLLAMA_MODEL


router = APIRouter(prefix="/api/v1", tags=["Chat"])


class ChatRequest(BaseModel):
	question: str = Field(
		...,
		min_length=1,
		description="Question asked by the user"
	)

	top_k: int = Field(
		default=3,
		ge=1,
		le=10,
		description="Number of document chunks to retrieve"
	)


@router.post("/chat")
def chat(request: ChatRequest):
	try:
		result = answer_question(
			question=request.question,
			top_k=request.top_k
		)

		return {
			"request_id": str(uuid.uuid4()),
			"answer": result["answer"],
			"sources": result["sources"],
			"model": OLLAMA_MODEL
		}

	except requests.RequestException:
		raise HTTPException(
			status_code=503,
			detail="LLM service is currently unavailable."
		)
