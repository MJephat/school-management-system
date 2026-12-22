
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AuditActivityResponse(BaseModel):
    id: str
    action: str
    entity_type: str
    entity_id: str | None = None
    details: dict[str, Any] | None = None
    user_name: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )
