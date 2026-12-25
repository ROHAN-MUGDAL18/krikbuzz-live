
from fastapi import APIRouter, HTTPException

from app.database import SessionLocal
from app.match_models import Match
from app.services.prediction_service import predict_final_score

router = APIRouter(
    prefix="/api/matches",
    tags=["Predictions"]
)


@router.get("/{match_id}/prediction")
def get_match_prediction(match_id: str):
    db = SessionLocal()

    try:
        match = db.get(Match, match_id)

        if not match:
            raise HTTPException(
                status_code=404,
                detail="Match not found"
            )

        prediction = predict_final_score(match)

        return {
            "match_id": match.id,
            "team_a": match.team_a,
            "team_b": match.team_b,
            "current_score": match.total_runs,
            "wickets": match.wickets,
            **prediction
        }

    finally:
        db.close()
