from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class UploadResponse(BaseModel):
    id: str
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
    conversation_id: Optional[str] = None

class AgentResponse(BaseModel):
    conversation_id: str
    answer: str
    tool_calls: List[ToolCallTrace]
class DocumentMetadata(BaseModel):
    id: str
    document_name: str
    file_type: str
    chunks_indexed: int
    uploaded_at: str
class DocumentListResponse(BaseModel):
    count: int
    documents: List[DocumentMetadata]

class DeleteDocumentResponse(BaseModel):
    id: str
    document_name: str
    message: str


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=2)
    conversation_id: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=10)

class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    answered: bool
    sources: List[SourceReference]

class ConversationMessage(BaseModel):
    id: int
    role: str
    content: str
    metadata: Optional[Dict[str, Any]] = None
    created_at: str


class ConversationResponse(BaseModel):
    id: str
    created_at: str
    updated_at: str
    messages: List[ConversationMessage]