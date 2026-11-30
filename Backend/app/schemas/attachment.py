from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AttachmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    uploader_id: int
    uploader_name: str | None = None
    original_name: str
    content_type: str
    size: int
    created_at: datetime
