
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from app.database import SessionLocal
from app.match_models import Ball
from app.services.websocket_manager import manager

router = APIRouter()


def serialize_ball(ball):
    """Convert a database Ball object into JSON-safe data."""

    return {
        "seq": ball.seq,
        "over_number": ball.over_number,
        "ball_number": ball.ball_number,
        "batter_runs": ball.batter_runs,
        "extras": ball.extras,
        "extra_type": ball.extra_type,
        "is_legal": ball.is_legal,
        "is_wicket": ball.is_wicket,
        "wicket_type": ball.wicket_type,
        "total_runs": ball.batter_runs + ball.extras,
    }


@router.websocket("/ws/matches/{match_id}")
async def match_websocket(
    websocket: WebSocket,
    match_id: str,
    since: int = 0
):
    await manager.connect(match_id, websocket)

    try:
                # Replay previously missed deliveries
        with SessionLocal() as db:
            query = (
                select(Ball)
                .where(
                    Ball.match_id == match_id,
                    Ball.seq > since
                )
                .order_by(Ball.seq.asc())
            )

            missed_balls = db.execute(query).scalars().all()

            for ball in missed_balls:
                await websocket.send_json({
                    "type": "delivery",
                    "match_id": match_id,
                    "seq": ball.seq,
                    "ball": serialize_ball(ball),
                    "score": None
                })

        # Keep the connection alive
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        pass

    finally:
        await manager.disconnect(match_id, websocket)
