from app.services.chat_moderation import moderate_chat_message
from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    WebSocket,
    WebSocketDisconnect
)
from fastapi.websockets import WebSocketState
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db
from app.dependencies import get_current_user, require_admin
from app.match_models import Match
from app.models import User, ChatMessage
from app.security import decode_access_token
from app.services.chat_manager import chat_manager


router = APIRouter(prefix="/api/matches", tags=["Live Chat"])


import time
from collections import defaultdict, deque
from threading import Lock

BLOCKED_WORDS = {
    "badword1",
    "badword2",
    "badword3"
}

# In-memory rate limiter: 5 messages per user every 10 seconds
MESSAGE_LIMIT = 5
MESSAGE_WINDOW = 10

user_message_times = defaultdict(deque)
rate_limit_lock = Lock()


def is_rate_limited(user_id: int) -> bool:
    now = time.monotonic()

    with rate_limit_lock:
        timestamps = user_message_times[user_id]

        while timestamps and now - timestamps[0] >= MESSAGE_WINDOW:
            timestamps.popleft()

        if len(timestamps) >= MESSAGE_LIMIT:
            return True

        timestamps.append(now)
        return False


def serialize_message(message, username):
    return {
        "id": message.id,
        "match_id": message.match_id,
        "user_id": message.user_id,
        "username": username,
        "message": message.message,
        "created_at": message.created_at.isoformat()
    }


def is_message_allowed(message):
    if not message or not message.strip():
        return False

    if len(message) > 500:
        return False

    words = message.lower().split()

    return not any(word in BLOCKED_WORDS for word in words)


def authenticate_websocket(websocket: WebSocket):
    token = websocket.query_params.get("token")

    if not token:
        return None

    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])

        with SessionLocal() as db:
            user = db.get(User, user_id)

            if user is None:
                return None

            return {
                "id": user.id,
                "name": user.name,
                "role": user.role.value
            }

    except Exception:
        return None


@router.get("/{match_id}/chat")
def get_chat_history(
    match_id: str,
    db: Session = Depends(get_db)
):
    match = db.get(Match, match_id)

    if not match:
        raise HTTPException(404, "Match not found")

    query = (
        select(ChatMessage, User.name)
        .join(User, ChatMessage.user_id == User.id)
        .where(
            ChatMessage.match_id == match_id,
            ChatMessage.is_deleted == False
        )
        .order_by(ChatMessage.created_at.desc())
        .limit(50)
    )

    results = db.execute(query).all()

    messages = [
        serialize_message(message, username)
        for message, username in reversed(results)
    ]

    return {"messages": messages}


@router.websocket("/ws/chat/{match_id}")
async def chat_websocket(websocket: WebSocket, match_id: str):

    user = authenticate_websocket(websocket)

    if not user:
        await websocket.close(code=1008)
        return

    with SessionLocal() as db:
        match = db.get(Match, match_id)

        if not match:
            await websocket.close(code=1008)
            return

    await chat_manager.connect(match_id, websocket)

    try:
        while True:
            content = await websocket.receive_json()

            message_text = content.get("message", "")

            if not is_message_allowed(message_text):
                await websocket.send_json({
                    "type": "error",
                    "message": "Message is empty, too long, or contains blocked content."
                })
                continue

            if not moderate_chat_message(message_text):
                await websocket.send_json({
                    "type": "error",
                    "message": "Your message was blocked by AI moderation."
                })
                continue

            if is_rate_limited(user["id"]):
                await websocket.send_json({
                    "type": "error",
                    "message": "Rate limit exceeded. Maximum 5 messages every 10 seconds."
                })
                continue

            with SessionLocal() as db:
                message = ChatMessage(
                    match_id=match_id,
                    user_id=user["id"],
                    message=message_text.strip()
                )

                db.add(message)
                db.commit()
                db.refresh(message)

                event = {
                    "type": "chat_message",
                    "message": serialize_message(
                        message,
                        user["name"]
                    )
                }

            await chat_manager.broadcast(match_id, event)

    except WebSocketDisconnect:
        pass

    finally:
        await chat_manager.disconnect(match_id, websocket)


@router.delete("/chat/messages/{message_id}")
def delete_chat_message(
    message_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    message = db.get(ChatMessage, message_id)

    if not message:
        raise HTTPException(404, "Message not found")

    message.is_deleted = True
    db.commit()

    return {
        "message": "Chat message deleted successfully",
        "message_id": message_id
    }
