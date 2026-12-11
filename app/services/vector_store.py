from typing import Any, Dict, List
from app.config import Settings
from app.services.document_processor import DocumentChunk


class VectorStore:

    # def __init__(self) -> None:
    # initializing of model keys , chroma db etc

    # def _embed(self, texts:)
        # generation of embeddings logic here

    def add_chunks(self, chunks: List[DocumentChunk]) -> int:
        if not chunks:
            return 0

        texts = [c.text for c in chunks]
        embeddings = self._embed(texts)
        ids = [c.chunk_id for c in chunks]
        metadatas = [
            {
                "document_name": c.document_name,
                "page_number": c.page_number if c.page_number is not None else -1,
                "chunk_id": c.chunk_id,
            }
            for c in chunks
        ]

        self.collection.upsert(
            ids = ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )
        return len(chunks)


    def search(self, query: str, top_k:int = Settings.TOP_K) -> List[Dict[str, Any]]:
        if self.collection.count() == 0:
            return []

        query_embedding = self._embed([query]) [0]
        results = self.collection.query(
            query_embedding=[query_embedding],
            n_result=min(top_k, self.collection.count()),
            include = ["documents", "metadatas", "distances"],
        )

        matches: List[Dict[str, Any]] = []
        docs = results["documents"] [0]
        metas = results["metadatas"] [0]
        distances = results["distances"] [0]

        for doc, meta, dist in zip(docs, metas, distances):
            if dist <= Settings.MAX_COSINE_DISTANCE:
                page_val = meta["page_number"]
                matches.append(
                    {
                        "document_name": meta["document_name"],
                        "page_number": None if page_val == -1 else page_val,
                        "chunk_id": meta["chunk_id"],
                        "text": doc,
                        "relevance_score": round(1.0 - dist, 4)
                    }
                )
        return matches