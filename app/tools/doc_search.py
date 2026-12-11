from app.services.vector_store import VectorStore
import json

# Document Search • Search the uploaded document collection. • Return relevant content with source references. 
def make_doc_search_tool(vector_store: VectorStore):
    def search_documents(query: str, top_k: int = 5) -> str:
        if not query or not query.strip():
            return json.dumps(f"query cannot be empty")

        top_k = max(1, min(top_k, 10))
        matches = vector_store.search(query=query.strip(), top_k=top_k)

        if not matches:
            return json.dumps({"matches": [], "message": "no relevant document found"})

        return json.dumps({"matches": matches}, ensure_ascii=False)

    return search_documents