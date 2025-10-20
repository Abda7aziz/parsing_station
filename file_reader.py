# file_reader.py
import pathlib
import uuid
import json
from typing import Any, Dict, List
from utils import Segment,segments_to_chunks
from pdf_parser import parse_pdf
from word_parser import parse_docx

# --- import your helpers ---
# from your_module import parse_pdf, parse_docx, Segment, segments_to_chunks

def read_file(path: str, ocr: bool = False):
    """Read different document types and return a list of Segment objects."""
    ext = pathlib.Path(path).suffix.lower()
    doc_id = f"{uuid.uuid4().hex[:8]}-{pathlib.Path(path).stem}"

    if ext == ".pdf":
        return parse_pdf(path, doc_id, ocr=ocr)
    elif ext == ".docx":
        return parse_docx(path, doc_id)
    elif ext in {".txt", ".md"}:
        text = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
        return [Segment(doc_id, text)]
    elif ext == ".csv":
        text = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
        return [Segment(doc_id, text, kind="table", meta={"format": "csv"})]
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def read_chunks(path: str, ocr: bool = False, max_chars: int = 1200) -> Dict[str, Any]:
    """Always return the standardized {'chunks': [...] } schema."""
    return segments_to_chunks(read_file(path, ocr=ocr), max_chars)