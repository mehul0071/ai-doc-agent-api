from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class UploadResponse(BaseModel):
    document_name: str
    chunks_indexed: int
    message: str

class SourceReference(BaseModel):
    document_name: str
    page_number: Optional[int]
    chunk_id: str
    relevance_score: float
    snippet: str

class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=2)
    top_k: int = Field(default=5, ge=1, le=10)

class QuestionResponse(BaseModel):
    answer: str
    answered: bool
    sources: List[SourceReference]

class ToolCallTrace(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    results: str

class AgentRequest(BaseModel):
    query: str = Field(..., min_length=1)

class AgentResponse(BaseModel):
    answer: str
    tool_calls: List[ToolCallTrace]