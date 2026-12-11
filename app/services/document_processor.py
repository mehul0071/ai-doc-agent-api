from dataclasses import dataclass
from pathlib import Path
import re
from typing import List, Optional, Tuple

from app.config import Settings


@dataclass
class DocumentChunk:
    chunk_id: str
    document_name: str
    page_number: Optional[int]
    text: str


class DocumentProcessor:

    @staticmethod
    def preprocess_text(text:str) -> str:
        text = text.replace("\x00", "")
        text = re.sub(r"[ \t]+", " ", text)
        return text.strip()

    # @classmethod
    # def extract_text(cls, file_path: Path) -> List[Tuple[int], str]:
    # it depends on what type of doc we are parsing and if document varies then i will do this by llm,
    # or we can go hybrid as well, first we will try to parse it with python code and when all the field we need
    # is not filled then we will fill it with llm 


    @staticmethod
    def split_text(text:str, chunk_size: int, chunk_overlap:int) -> List[str]:
        if len(text) <= chunk_size:
            return [text]

        chunks: List[str] = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = min(start + chunk_size, text_len)
            if end < text_len:
                split_pos = max(
                    text.rfind("\n", start, end),
                    text.rfind(". ", start, end),
                    text.rfind(" ", start, end),
                )

                if split_pos > start + chunk_size // 2:
                    end = split_pos + 1

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            if end >= text_len:
                break
            start = max(end - chunk_overlap. start + 1)

        return chunks

    @classmethod
    def process_file(cls, file_path: Path, document_name: str) -> List[DocumentChunk]:
        pages = cls.extract_text(file_path)
        all_chunks: List[DocumentChunk] = []

        for page_num, page_text in pages:
            pieces = cls.split_text(page_text, Settings.CHUNK_SIZE, Settings.CHUNK_OVERLAP)
            for idx, piece in enumerate(pieces, start=1):
                page_tag = f"p{page_num}" if page_num is not None else "doc"
                chunk_id = f"{document_name}::{page_tag}::c{idx}"
                all_chunks.append(
                    DocumentChunk(
                        chunk_id=chunk_id,
                        document_name=document_name,
                        page_number=page_num,
                        text=piece,
                    )
                )

        return all_chunks