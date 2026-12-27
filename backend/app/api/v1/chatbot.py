import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.repositories.conversation_repository import ConversationRepository
from app.agents.orchestrator import skinmatch_orchestrator
from app.schemas.chatbot import (
    ChatMessageRequest,
    ChatMessageResponse,
    ConversationResponse,
    MessageItem
)

router = APIRouter(prefix="/chat", tags=["AI Chatbot"])


@router.post("", response_model=ChatMessageResponse)
async def send_chat_message(
    req: ChatMessageRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ConversationRepository(db)
    
    # 1. Resolve conversation
    if req.conversation_id:
        conv = await repo.get_by_id(req.conversation_id, current_user.id)
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found.")
    else:
        conv = await repo.get_or_create_active(current_user.id)

    # 2. Save user message to database
    await repo.add_message(conv.id, role="user", content=req.message)

    # 3. Invoke Central LangGraph Orchestrator with User Context
    initial_state = {
        "request_id": str(uuid.uuid4()),
        "user_id": str(current_user.id),
        "request_type": "chatbot",
        "chatbot_question": req.message,
        "errors": [],
        "completed_steps": []
    }

    final_state = await skinmatch_orchestrator.ainvoke(
        initial_state,
        config={"configurable": {"db": db}}
    )

    reply_text = final_state.get("chatbot_response") or "I am here to help you understand your skin and routines."
    intent = final_state.get("chat_intent") or "consultation"
    context_sources = final_state.get("context_sources_used") or []

    # 4. Save assistant reply to database
    assistant_msg = await repo.add_message(
        conv.id,
        role="assistant",
        content=reply_text,
        metadata_json={
            "intent": intent,
            "sources": context_sources
        }
    )

    return ChatMessageResponse(
        conversation_id=conv.id,
        reply=reply_text,
        intent=intent,
        context_sources_used=context_sources,
        suggested_actions=[
            "Check current morning routine",
            "Find a gentle cleanser",
            "Log today's skin observations"
        ],
        created_at=assistant_msg.created_at
    )


@router.get("/conversations", response_model=List[ConversationResponse])
async def list_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ConversationRepository(db)
    convs = await repo.list_conversations(current_user.id)
    return [
        ConversationResponse(
            id=c.id,
            title=c.title,
            created_at=c.created_at,
            message_count=len(c.messages)
        )
        for c in convs
    ]


@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageItem])
async def get_conversation_messages(
    conversation_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    repo = ConversationRepository(db)
    conv = await repo.get_by_id(conversation_id, current_user.id)
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    messages = await repo.get_messages(conversation_id)
    return messages

