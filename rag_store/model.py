from typing import List, Optional, Dict

from pydantic import BaseModel, Field


class RagStore(BaseModel):
    rag: List[Dict] = Field(default_factory=lambda: [{"source": ""}])


class UpdateRagStore(BaseModel):
    rag: Optional[List[Dict]] = None
