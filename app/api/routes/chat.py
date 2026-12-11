from fastapi import APIRouter, Depends

from app.api.dependencies import get_db, get_qa_service
from app.models.schemas import ChatRequest, ChatResponse, ConversationResponse
from app.services.database import DatabaseService
from app.services.qa_service import QAService

router = APIRouter(tags=["Chat & Conversations"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    qa_service: QAService = Depends(get_qa_service),
):
    return qa_service.answer_question(
        question=request.question,
        conversation_id=request.conversation_id,
        top_k=request.top_k,
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    db: DatabaseService = Depends(get_db),
):
    conv = db.get_conversation(conversation_id)
    if not conv:
        raise Exception(f"Conversation '{conversation_id}' not found.")
    return ConversationResponse(**conv)