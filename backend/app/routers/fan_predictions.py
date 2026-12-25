
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from typing import Optional
from app.dependencies import get_current_user, require_admin

from app.database import get_db
from app.dependencies import get_current_user
from app.match_models import Match
from app.models import FanPrediction, User

router = APIRouter(
    prefix="/api/matches",
    tags=["Fan Predictions"]
)


class PredictionRequest(BaseModel):
    predicted_score: int = Field(ge=0, le=500)
    predicted_winner: str = Field(min_length=1, max_length=100)

class MatchResultRequest(BaseModel):
    winner_team: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )
@router.post("/{match_id}/fan-predictions")
def submit_prediction(
    match_id: str,
    request: PredictionRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    match = db.get(Match, match_id)

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    if match.status != "LIVE":
        raise HTTPException(
            status_code=400,
            detail="Predictions are closed for this match"
        )

    if request.predicted_winner not in [match.team_a, match.team_b]:
        raise HTTPException(
            status_code=400,
            detail="Select one of the teams playing this match"
        )

    existing = db.scalar(
        select(FanPrediction).where(
            FanPrediction.match_id == match_id,
            FanPrediction.user_id == user.id
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="You have already predicted for this match"
        )

    prediction = FanPrediction(
        match_id=match_id,
        user_id=user.id,
        predicted_score=request.predicted_score,
        predicted_winner=request.predicted_winner
    )

    try:
        db.add(prediction)
        db.commit()
        db.refresh(prediction)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="You have already predicted for this match"
        )

    return {
        "message": "Prediction submitted successfully",
        "prediction_id": prediction.id,
        "match_id": match_id,
        "predicted_score": prediction.predicted_score,
        "predicted_winner": prediction.predicted_winner
    }


@router.get("/{match_id}/leaderboard")
def get_leaderboard(
    match_id: str,
    db: Session = Depends(get_db)
):
    match = db.get(Match, match_id)

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    predictions = db.execute(
        select(FanPrediction, User.name)
        .join(User, FanPrediction.user_id == User.id)
        .where(FanPrediction.match_id == match_id)
    ).all()

    leaderboard = []

    for prediction, username in predictions:
        score_points = 0
        winner_points = 0

        if match.status == "COMPLETED":
            difference = abs(
                prediction.predicted_score - match.total_runs
            )

            if difference == 0:
                score_points = 100
            elif difference <= 5:
                score_points = 50
            elif difference <= 10:
                score_points = 25

            if match.winner_team is not None:
                winner_points = (
                    50
                    if prediction.predicted_winner == match.winner_team
                    else 0
                )

        total_points = score_points + winner_points

        leaderboard.append({
            "user_id": prediction.user_id,
            "username": username,
            "predicted_score": prediction.predicted_score,
            "predicted_winner": prediction.predicted_winner,
            "actual_score": (
                match.total_runs
                if match.status == "COMPLETED"
                else None
            ),
            "actual_winner": match.winner_team,
            "score_points": score_points,
            "winner_points": winner_points,
            "points": total_points
        })

    leaderboard.sort(
        key=lambda item: item["points"],
        reverse=True
    )

    previous_points = None
    current_rank = 0

    for index, item in enumerate(leaderboard, start=1):
        if item["points"] != previous_points:
            current_rank = index
            previous_points = item["points"]

        item["rank"] = current_rank

    return {
        "match_id": match_id,
        "match_status": match.status,
        "team_a": match.team_a,
        "team_b": match.team_b,
        "actual_winner": match.winner_team,
        "leaderboard": leaderboard
    }

@router.post("/{match_id}/result")
def declare_match_result(
    match_id: str,
    request: MatchResultRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    match = db.get(Match, match_id)

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    if match.status != "COMPLETED":
        raise HTTPException(
            status_code=400,
            detail="Only completed matches can have a result declared"
        )

    if (
        request.winner_team is not None
        and request.winner_team not in [match.team_a, match.team_b]
    ):
        raise HTTPException(
            status_code=400,
            detail="Winner must be one of the teams in this match"
        )

    match.winner_team = request.winner_team

    predictions = db.scalars(
        select(FanPrediction).where(
            FanPrediction.match_id == match_id
        )
    ).all()

    for prediction in predictions:
        difference = abs(
            prediction.predicted_score - match.total_runs
        )

        if difference == 0:
            score_points = 100
        elif difference <= 5:
            score_points = 50
        elif difference <= 10:
            score_points = 25
        else:
            score_points = 0

        winner_points = (
            50
            if (
                request.winner_team is not None
                and prediction.predicted_winner == request.winner_team
            )
            else 0
        )

        prediction.points = score_points + winner_points

    db.commit()

    return {
        "message": "Match result saved successfully",
        "match_id": match_id,
        "winner_team": match.winner_team,
        "predictions_updated": len(predictions)
    }