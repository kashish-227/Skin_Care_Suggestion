import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    message: str
    conversation_id: Optional[uuid.UUID] = None


class ChatMessageResponse(BaseModel):
    conversation_id: uuid.UUID
    reply: str
    intent: str
    context_sources_used: List[str] = Field(default_factory=list)
    suggested_actions: List[str] = Field(default_factory=list)
    created_at: datetime


class ConversationResponse(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    message_count: int = 0

    class Config:
        from_attributes = True


class MessageItem(BaseModel):
    id: uuid.UUID
    role: str
    content: str
    metadata_json: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    class Config:
        from_attributes = True

