from enum import Enum
from typing import Optional, List

from pydantic import BaseModel, Field

class StatusEnum(Enum):
    INITIALIZED = "initialized"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    IN_REVIEW = "in_review"
    APPROVE = "approved"
    SCHEDULED = "scheduled"
    PENDING = "pending"
    PUBLISHED = "published"
    
    
class UpdatePostModel(BaseModel):
    blog: Optional[List[str]] = Field(None)
    status: Optional[StatusEnum] = Field(None)

    class Config:
        keep_untouched = (Optional,)
        use_enum_values = True

    def model_dump(self, *args, **kwargs):
        data = super().model_dump(*args, **kwargs)
        return {k: v for k, v in data.items() if v is not None}


class RegeneratePostModel(BaseModel):
    blog: str = Field(None)
    feedback: str = Field(None)

    class Config:
        keep_untouched = (Optional,)
        use_enum_values = True

    def model_dump(self, *args, **kwargs):
        data = super().model_dump(*args, **kwargs)
        return {k: v for k, v in data.items() if v is not None}


class PlatformEnum(str, Enum):
    blog = "blog"
    dev_to = "dev_to"
    # facebook = "facebook"
    # twitter = "twitter"
    # linkedin = "linkedin"
    # instagram = "instagram"
    # pinterest = "pinterest"
    # youtube = "youtube"




class BlogStyles(Enum):
    BUZZFEED = "Informal, pop culture-heavy content with frequent use of listicles, quizzes, and memes."
    THE_NEW_YORKER = (
        "Known for long-form, in-depth articles with a sophisticated, literary tone."
    )
    VICE = "Recognized for edgy, provocative content often focused on subcultures and controversial topics."
    GOOP = "Wellness-focused content with a luxurious, aspirational tone."
    THE_ONION = "Famous for satirical news articles with deadpan humor."
    WIRED = "Tech-savvy content with a mix of in-depth reporting and futuristic speculation."
    REFINERY29 = "Millennial-focused lifestyle content with a feminist angle."
    MEDIUM = "Personal, often introspective essays from various contributors."
    CRACKED = "Humorous listicles and irreverent takes on history and pop culture."
