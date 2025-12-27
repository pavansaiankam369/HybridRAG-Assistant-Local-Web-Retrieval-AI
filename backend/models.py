from pydantic import BaseModel
from typing import Optional

class QueryRequest(BaseModel):
    question: str
    use_web: bool = True  # Default: enable web fallback

class QueryResponse(BaseModel):
    answer: str
