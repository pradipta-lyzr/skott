import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel
from pydantic import Field


class TopicModel(BaseModel):
    topic_id: Optional[str] = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    context: str
    created_at: Optional[str] = datetime.utcnow().isoformat()
    enabled: bool = False
    internet_search: bool = True


class UpdateProjectModel(BaseModel):
    name: Optional[str] = Field(None)
    org: Optional[str] = Field(None)
    activate: Optional[bool] = Field(True)
    human_in_loop: Optional[bool] = Field(None)
    post_limit: Optional[int] = Field(None)
    example_blogs: Optional[List[str]] = Field(None)
    instructions: Optional[str] = (Field(None),)
    image_library: Optional[bool] = Field(None)
    external_image_providers: Optional[bool] = Field(None)
    ai_image_providers: Optional[bool] = Field(None)

    class Config:
        keep_untouched = (Optional,)
        use_enum_values = True

    def model_dump(self, *args, **kwargs):
        data = super().model_dump(*args, **kwargs)
        return {k: v for k, v in data.items() if v is not None}
