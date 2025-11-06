# file_reader.py
import pathlib
import uuid
import json
from typing import Any, Dict, List
from utils import Segment,segments_to_chunks
from parser.pdf_parser import parse_pdf
from parser.word_parser import parse_docx
from parser.excel_parser import extract_excel

# --- import your helpers ---
# from your_module import parse_pdf, parse_docx, Segment, segments_to_chunks

def read_file(path: str, ocr: bool = False):
    """Read different document types and return a list of Segment objects."""
    ext = pathlib.Path(path).suffix.lower()
    doc_title = f"{pathlib.Path(path).stem}"
    # print(doc_title)

    if ext == ".pdf":
        return parse_pdf(path, ocr=ocr)
    elif ext == ".docx":
        return parse_docx(path)
    elif ext in {".txt", ".md"}:
        text = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
        return [Segment(text)]
    elif ext == ".csv":
        text = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
        return [Segment(text, kind="table", meta={"format": "csv"})]
    elif ext == ".xlsx":
        return extract_excel(path)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def read_chunks(domain,path: str,title: str, ocr: bool = False, max_chars: int = 1200) -> Dict[str, Any]:
    """Always return the standardized {'chunks': [...] } schema."""
    seg_input = read_file(path, ocr=ocr)
    return segments_to_chunks(domain,seg_input,title, max_chars)