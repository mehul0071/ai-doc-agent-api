import logging
from fastapi import APIRouter, Depends
from app.api.dependencies import get_agent_service, get_db
from app.models.schemas import AgentRequest, AgentResponse
from app.services.agent import AgentService
from app.services.database import DatabaseService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/agent", tags=["Agent"])


@router.post("/execute", response_model=AgentResponse)
async def execute_agent(
    request: AgentRequest,
    agent_service: AgentService = Depends(get_agent_service),
    db: DatabaseService = Depends(get_db),
):
    conv_id = db.ensure_conversation(request.conversation_id)

    try:
        result = agent_service.run(request.query)
    except Exception as exc:
        logger.error("LLM call failed during agent execution: %s", exc)
        raise Exception("AI provider is currently unavailable.") from exc

    db.add_message(conv_id, "user", request.query)
    db.add_message(
        conv_id,
        "assistant",
        result.answer,
        {"tool_calls": [tc.model_dump() for tc in result.tool_calls]},
    )

    return AgentResponse(
        conversation_id=conv_id,
        answer=result.answer,
        tool_calls=result.tool_calls,
    )