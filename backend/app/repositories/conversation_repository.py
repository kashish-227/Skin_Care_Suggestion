import uuid
from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.conversation import Conversation, Message


class ConversationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_or_create_active(self, user_id: uuid.UUID) -> Conversation:
        stmt = select(Conversation).where(
            Conversation.user_id == user_id
        ).order_by(desc(Conversation.created_at)).limit(1)
        res = await self.db.execute(stmt)
        conv = res.scalar_one_or_none()
        if not conv:
            conv = Conversation(user_id=user_id, title="Skin Consultation")
            self.db.add(conv)
            await self.db.flush()
            await self.db.refresh(conv)
        return conv

    async def get_by_id(self, conversation_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Conversation]:
        stmt = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_conversations(self, user_id: uuid.UUID) -> List[Conversation]:
        stmt = select(Conversation).where(
            Conversation.user_id == user_id
        ).order_by(desc(Conversation.created_at))
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def add_message(
        self, conversation_id: uuid.UUID, role: str, content: str, metadata_json: Optional[dict] = None
    ) -> Message:
        msg = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            metadata_json=metadata_json or {}
        )
        self.db.add(msg)
        await self.db.flush()
        await self.db.refresh(msg)
        return msg

    async def get_messages(self, conversation_id: uuid.UUID, limit: int = 50) -> List[Message]:
        stmt = select(Message).where(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

