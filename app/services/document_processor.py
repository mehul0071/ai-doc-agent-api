from dataclasses import dataclass
from pathlib import Path
import re
from typing import List, Optional, Tuple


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
            pieces = cls   