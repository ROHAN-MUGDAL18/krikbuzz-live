
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select, func

from app.database import SessionLocal
from app.match_models import Match, Ball

router = APIRouter(
    prefix="/api/matches",
    tags=["Matches"]
)


def format_overs(legal_balls):

    return f"{legal_balls // 6}.{legal_balls % 6}"


def match_response(match, db):

    overs = format_overs(match.legal_balls)

    run_rate = (
        round(match.total_runs / (match.legal_balls / 6), 2)
        if match.legal_balls else 0.0
    )

    total_extras = db.scalar(
    select(func.coalesce(func.sum(Ball.extras), 0))
    .where(Ball.match_id == match.id)
     ) or 0

    return {
        "id": match.id,
        "team_a": match.team_a,
        "team_b": match.team_b,
        "total_runs": match.total_runs,
        "wickets": match.wickets,
        "legal_balls": match.legal_balls,
        "overs": overs,
        "run_rate": run_rate,
        "status": match.status,
        "extras": total_extras,
    }


@router.get("")
def get_matches():

    db = SessionLocal()

    try:
        matches = db.scalars(
            select(Match).order_by(Match.created_at.desc())
        ).all()

        return {
            "matches": [
                match_response(match, db)
                for match in matches
            ]
        }

    finally:
        db.close()


@router.get("")
def get_matches():
    db = SessionLocal()
    try:
        extras_query = (
            select(
                Ball.match_id.label("match_id"),
                func.coalesce(func.sum(Ball.extras), 0).label("extras")
            )
            .group_by(Ball.match_id)
            .subquery()
        )

        rows = db.execute(
            select(
                Match,
                func.coalesce(extras_query.c.extras, 0).label("extras")
            )
            .outerjoin(
                extras_query,
                Match.id == extras_query.c.match_id
            )
            .order_by(Match.created_at.desc())
        ).all()

        return {
            "matches": [
                {
                    "id": match.id,
                    "team_a": match.team_a,
                    "team_b": match.team_b,
                    "total_runs": match.total_runs,
                    "wickets": match.wickets,
                    "legal_balls": match.legal_balls,
                    "overs": format_overs(match.legal_balls),
                    "run_rate": (
                        round(match.total_runs / (match.legal_balls / 6), 2)
                        if match.legal_balls else 0.0
                    ),
                    "status": match.status,
                    "extras": extras or 0,
                }
                for match, extras in rows
            ]
        }
    finally:
        db.close()


@router.get("/{match_id}/balls")
def get_match_balls(
    match_id: str,
    since: int = Query(default=0, ge=0)
):

    db = SessionLocal()

    try:
        match = db.get(Match, match_id)

        if not match:
            raise HTTPException(
                status_code=404,
                detail="Match not found"
            )

        balls = db.scalars(
            select(Ball)
            .where(
                Ball.match_id == match_id,
                Ball.seq > since
            )
            .order_by(Ball.seq.asc())
        ).all()

        return {
            "balls": [
                {
                    "seq": ball.seq,
                    "innings": ball.innings,
                    "over_number": ball.over_number,
                    "ball_number": ball.ball_number,
                    "batter_runs": ball.batter_runs,
                    "extras": ball.extras,
                    "extra_type": ball.extra_type,
                    "total_runs": (
                        ball.batter_runs + ball.extras
                    ),
                    "is_legal": ball.is_legal,
                    "is_wicket": ball.is_wicket,
                    "wicket_type": ball.wicket_type
                }
                for ball in balls
            ]
        }

    finally:
        db.close()
