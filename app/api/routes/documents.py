import logging
import shutil
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, UploadFile, status
from app.api.dependencies import get_db, get_vector_store
from app.config import settings
from app.models.schemas import DeleteDocumentResponse, DocumentListResponse, DocumentMetadata, UploadResponse
from app.services.database import DatabaseService
from app.services.document_processor import DocumentProcessor
from app.services.vector_store import VectorStore

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["Documents"])

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    db: DatabaseService = Depends(get_db),
    vector_store: VectorStore = Depends(get_vector_store),
):
    if not file.filename:
        raise Exception("Uploaded file must have a filename.")

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise Exception(f"Unsupported file type '{ext}'. Allowed: PDF, TXT, MD.")

    doc_id = str(uuid.uuid4())
    safe_name = f"{doc_id}_{Path(file.filename).name}"
    dest_path = settings.UPLOAD_DIR / safe_name

    with dest_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        chunks = DocumentProcessor.process_file(dest_path, document_name=file.filename)
        if not chunks:
            dest_path.unlink(missing_ok=True)
            raise Exception("No extractable text found in the uploaded file.")

        chunks_indexed = vector_store.add_chunks(chunks)
        db.save_document(
            doc_id=doc_id,
            document_name=file.filename,
            file_path=str(dest_path),
            file_type=ext.lstrip("."),
            chunks_indexed=chunks_indexed,
        )
        logger.info("Uploaded '%s' (id=%s, chunks=%d)", file.filename, doc_id, chunks_indexed)
        return UploadResponse(
            id=doc_id,
            document_name=file.filename,
            chunks_indexed=chunks_indexed,
            message="Document uploaded and indexed successfully.",
        )
    except Exception:
        raise
    except Exception:
        dest_path.unlink(missing_ok=True)
        raise


@router.get("", response_model=DocumentListResponse)
async def list_documents(db: DatabaseService = Depends(get_db)):
    docs = db.list_documents()
    return DocumentListResponse(
        count=len(docs),
        documents=[DocumentMetadata(**d) for d in docs],
    )


@router.delete("/{doc_id}", response_model=DeleteDocumentResponse)
async def delete_document(
    doc_id: str,
    db: DatabaseService = Depends(get_db),
    vector_store: VectorStore = Depends(get_vector_store),
):
    doc = db.get_document(doc_id)
    if not doc:
        raise Exception(f"Document '{doc_id}' not found.")

    vector_store.delete_by_document_name(doc["document_name"])
    Path(doc["file_path"]).unlink(missing_ok=True)
    db.delete_document(doc_id)

    logger.info("Deleted document '%s' (id=%s)", doc["document_name"], doc_id)
    return DeleteDocumentResponse(
        id=doc_id,
        document_name=doc["document_name"],
        message="Document deleted successfully.",
    )