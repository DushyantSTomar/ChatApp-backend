from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class MessageUser(BaseModel):
    id: int
    name: str
    avatar_url: Optional[str]

    class Config:
        from_attributes = True

class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    sender: MessageUser
    content: str
    created_at: datetime

    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    conversation_id: int
    sender_id: int
    content: str
