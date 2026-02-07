from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ConversationUser(BaseModel):
    id: int
    name: str
    avatar_url: Optional[str]

    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    conversation_id: int
    user: ConversationUser
    last_message: Optional[str]
    unread_count: int
    updated_at: datetime

    class Config:
        from_attributes = True
