import logging
from typing import List
from app.config import settings
from app.models.schemas import ChatResponse, SourceReference
from app.services.database import DatabaseService
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)

QA_SYSTEM_PROMPT = (
    "Answer the user's question using ONLY the provided document context. "
    "Cite document names and page numbers or chunk IDs inline. "
    "If the context does not contain enough information to answer, reply clearly that "
    "the uploaded documents do not contain this information."
)


class QAService:
    def __init__(self, vector_store: VectorStore, db: DatabaseService):
        self.vector_store = vector_store
        self.db = db
        self.client = settings.model_api_key

    def answer_question(
        self, question: str, conversation_id: str | None = None, top_k: int = 5
    ) -> ChatResponse:
        conv_id = self.db.ensure_conversation(conversation_id)
        matches = self.vector_store.search(query=question, top_k=top_k)

        if not matches:
            fallback = "I couldn't find relevant information in the uploaded documents to answer that question."
            self.db.add_message(conv_id, "user", question)
            self.db.add_message(conv_id, "assistant", fallback, {"answered": False, "sources": []})
            return ChatResponse(conversation_id=conv_id, answer=fallback, answered=False, sources=[])

        sources: List[SourceReference] = [
            SourceReference(
                document_name=m["document_name"],
                page_number=m["page_number"],
                chunk_id=m["chunk_id"],
                relevance_score=m["relevance_score"],
                snippet=m["text"][:250],
            )
            for m in matches
        ]

        context_blocks = [
            f"[{m['document_name']} | page={m['page_number']} | chunk={m['chunk_id']}]\n{m['text']}"
            for m in matches
        ]
        context_str = "\n\n---\n\n".join(context_blocks)

        conv_data = self.db.get_conversation(conv_id)
        history = [
            {"role": m["role"], "content": m["content"]}
            for m in (conv_data["messages"][-6:] if conv_data else [])
        ]

        messages = [
            {"role": "system", "content": QA_SYSTEM_PROMPT},
            *history,
            {"role": "user", "content": f"Context:\n{context_str}\n\nQuestion: {question}"},
        ]

        try:
            resp = self.client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                temperature=0.2,
            )
            answer_text = resp.choices[0].message.content or ""
        except Exception as exc:
            logger.error("LLM call failed during QA: %s", exc)
            raise Exception("AI provider is currently unavailable. Please try again later.") from exc

        self.db.add_message(conv_id, "user", question)
        self.db.add_message(
            conv_id,
            "assistant",
            answer_text,
            {"answered": True, "sources": [s.model_dump() for s in sources]},
        )

        return ChatResponse(
            conversation_id=conv_id,
            answer=answer_text,
            answered=True,
            sources=sources,
        )