from enum import Enum
from typing import Dict, Optional

from pydantic import BaseModel


class PlatformEnum(str, Enum):
    blog = "blog"
    dev_to = "dev_to"
    linked_in = "linked_in"
    medium = "medium"


class IntegrationRequest(BaseModel):
    project_id: str
    platform: PlatformEnum
    config: Dict
    enabled: bool = True
    auto_publish: bool = False


class IntegrationModel(BaseModel):
    integration_id: str
    project_id: str
    platform: PlatformEnum
    config: Dict
    enabled: bool
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    auto_publish: bool = False
