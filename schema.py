from typing import Any, Dict, List, Optional
from pydantic import BaseModel

class Chunk(BaseModel):
    text: str
    metadata: Dict[str, Any]
    chunk_index: str

class IngestRequest(BaseModel):
    domain: str
    domain_description: Optional[str] = ""
    document_metadata: Dict[str, Any]
    chunks: List[Chunk]

# A light segment class for intermediate parsing
class Segment(BaseModel):
    text: str
    meta: Dict[str, Any] = {}
    kind: str = "text"
