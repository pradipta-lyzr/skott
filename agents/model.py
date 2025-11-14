from typing import Optional
from pydantic import BaseModel, Field


class UpdateAgentModel(BaseModel):
    system_prompt: Optional[str] = Field(None)
    name: Optional[str] = Field(None)

    class Config:
        keep_untouched = (Optional,)
        use_enum_values = True

    def model_dump(self, *args, **kwargs):
        data = super().model_dump(*args, **kwargs)
        return {k: v for k, v in data.items() if v is not None}
