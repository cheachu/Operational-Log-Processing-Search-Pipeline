from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

class LogResult(BaseModel):
    id: str
    score: float
    data: Dict[str, Any]

class SearchResponse(BaseModel):
    query: str
    search_type: str
    results: List[LogResult]