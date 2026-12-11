from functools import lru_cache
from app.services.agent import AgentService
from app.services.database import DatabaseService
from app.services.qa_service import QAService
from app.services.vector_store import VectorStore


@lru_cache
def get_db() -> DatabaseService:
    return DatabaseService()


@lru_cache
def get_vector_store() -> VectorStore:
    return VectorStore()


@lru_cache
def get_qa_service() -> QAService:
    return QAService(vector_store=get_vector_store(), db=get_db())


@lru_cache
def get_agent_service() -> AgentService:
    return AgentService(vector_store=get_vector_store(), db=get_db())