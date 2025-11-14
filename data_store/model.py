from typing import List, Optional, Dict

from pydantic import BaseModel, Field


class DataStore(BaseModel):
    data: List[Dict] = Field(default_factory=lambda: [{"content": "", "source": ""}])


class UpdateDataStore(BaseModel):
    data: Optional[List[Dict]] = None
