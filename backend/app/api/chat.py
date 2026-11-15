from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import datetime
from backend.app.database.session import get_db
from backend.app.models.models import ChatSession, ChatMessage, ChatSource, User, Role
from backend.app.schemas.schemas import ChatRequest, ChatResponse, SourceCitation
from backend.app.auth.security import get_current_user
from backend.app.api.rag import assistant

router = APIRouter(prefix="/api/chat", tags=["Policy Chatbot"])

@router.post("", response_model=ChatResponse)
def handle_chat(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    # Get or create chat session
    session = None
    if req.session_id:
        session = db.query(ChatSession).filter(
            ChatSession.id == req.session_id,
            ChatSession.user_id == current_user.id
        ).first()

    if not session:
        session = ChatSession(
            user_id=current_user.id,
            title=question[:40] + ("..." if len(question) > 40 else ""),
            role_context=current_user.role
        )
        db.add(session)
        db.commit()
        db.refresh(session)

    # Retrieve prior messages for conversational memory context
    prior_msgs = db.query(ChatMessage).filter(
        ChatMessage.session_id == session.id
    ).order_by(ChatMessage.id.desc()).limit(6).all()
    prior_msgs.reverse()

    conversation_history = "\n".join([
        f"{'User' if m.sender == 'user' else 'Assistant'}: {m.message}"
        for m in prior_msgs if m.sender and m.message
    ])

    # Save user message
    user_msg = ChatMessage(
        session_id=session.id,
        sender="user",
        message=question,
        intent=None,
        confidence=1.0
    )
    db.add(user_msg)
    db.commit()

    # Query RAG policy assistant with conversation history
    rag_result = assistant.answer_query(question, conversation_history=conversation_history)

    # Save assistant message
    asst_msg = ChatMessage(
        session_id=session.id,
        sender="assistant",
        message=rag_result["answer"],
        intent=rag_result["intent"],
        confidence=rag_result["confidence"]
    )
    db.add(asst_msg)
    db.commit()
    db.refresh(asst_msg)

    # Save sources
    for src in rag_result.get("sources", []):
        db_src = ChatSource(
            message_id=asst_msg.id,
            document_name=src["document_name"],
            section=src.get("section"),
            page=src.get("page"),
            excerpt=src["excerpt"],
            score=src["score"]
        )
        db.add(db_src)
    db.commit()

    return ChatResponse(
        answer=rag_result["answer"],
        intent=rag_result["intent"],
        confidence=rag_result["confidence"],
        sources=[SourceCitation(**s) for s in rag_result["sources"]],
        disclaimer=rag_result["disclaimer"],
        session_id=session.id
    )

@router.get("/history")
def get_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    sessions = db.query(ChatSession).filter(ChatSession.user_id == current_user.id).order_by(ChatSession.id.desc()).all()
    history = []
    for s in sessions:
        msgs = []
        for m in s.messages:
            sources = [
                {
                    "document_name": src.document_name,
                    "section": src.section,
                    "page": src.page,
                    "excerpt": src.excerpt,
                    "score": src.score
                }
                for src in m.sources
            ]
            msgs.append({
                "id": m.id,
                "sender": m.sender,
                "message": m.message,
                "intent": m.intent,
                "confidence": m.confidence,
                "created_at": m.created_at.isoformat(),
                "sources": sources
            })
        history.append({
            "session_id": s.id,
            "title": s.title,
            "created_at": s.created_at.isoformat(),
            "messages": msgs
        })
    return history
