
from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_admin
from app.models import User, ChatMessage
from app.match_models import Match

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin Dashboard"]
)


@router.get("/users")
def get_users(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    users = db.execute(
        select(User).order_by(User.id.desc())
    ).scalars().all()

    return {
        "total_users": len(users),
        "users": [
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role.value
            }
            for user in users
        ]
    }


@router.get("/matches")
def get_matches(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    matches = db.execute(
        select(Match).order_by(Match.created_at.desc())
    ).scalars().all()

    return {
        "total_matches": len(matches),
        "matches": [
            {
                "id": match.id,
                "team_a": match.team_a,
                "team_b": match.team_b,
                "total_runs": match.total_runs,
                "wickets": match.wickets,
                "legal_balls": match.legal_balls,
                "status": match.status
            }
            for match in matches
        ]
    }


@router.get("/chat")
def get_all_chat_messages(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    results = db.execute(
        select(ChatMessage, User.name)
        .join(User, ChatMessage.user_id == User.id)
        .order_by(ChatMessage.created_at.desc())
        .limit(100)
    ).all()

    return {
        "total_messages": len(results),
        "messages": [
            {
                "id": message.id,
                "match_id": message.match_id,
                "user_id": message.user_id,
                "username": username,
                "message": message.message,
                "is_deleted": message.is_deleted,
                "created_at": message.created_at.isoformat()
            }
            for message, username in results
        ]
    }


@router.get("/stats")
def get_admin_stats(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    return {
        "total_users": db.scalar(select(func.count()).select_from(User)),
        "total_matches": db.scalar(select(func.count()).select_from(Match)),
        "total_messages": db.scalar(select(func.count()).select_from(ChatMessage))
    }
