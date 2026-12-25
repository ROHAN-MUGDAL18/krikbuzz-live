
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.match_models import Match
from app.services.match_qa_service import answer_match_question

router = APIRouter()


class MatchQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@router.post("/{match_id}/ask")
def ask_match(
    match_id: str,
    body: MatchQuestion,
    db: Session = Depends(get_db)
):
    match = db.get(Match, match_id)

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    legal_balls = match.legal_balls

    overs = f"{legal_balls // 6}.{legal_balls % 6}"

    run_rate = (
        round(match.total_runs / (legal_balls / 6), 2)
        if legal_balls > 0
        else 0
    )

    match_context = {
        "team_a": match.team_a,
        "team_b": match.team_b,
        "total_runs": match.total_runs,
        "wickets": match.wickets,
        "legal_balls": legal_balls,
        "overs": overs,
        "run_rate": run_rate,
        "extras": 0,
        "status": match.status
    }

    try:
        answer = answer_match_question(
            body.question,
            match_context
        )

        return {
            "question": body.question,
            "answer": answer,
            "match_id": match_id
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI service is temporarily unavailable"
        )
