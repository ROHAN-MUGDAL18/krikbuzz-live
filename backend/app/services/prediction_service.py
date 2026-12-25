
BASELINE_RUN_RATE = 8.0
MAX_OVERS = 20
MAX_LEGAL_BALLS = MAX_OVERS * 6


def predict_final_score(match):
    legal_balls = match.legal_balls
    current_runs = match.total_runs
    wickets = match.wickets

    # Calculate current run rate
    current_run_rate = (
        current_runs / (legal_balls / 6)
        if legal_balls > 0
        else BASELINE_RUN_RATE
    )

    # Completed match or all wickets lost
    if match.status == "COMPLETED" or wickets >= 10:
        return {
            "predicted_final_score": current_runs,
            "current_run_rate": round(current_run_rate, 2),
            "projected_run_rate": round(current_run_rate, 2),
            "remaining_overs": 0,
            "confidence": 100,
            "model": "completed_match"
        }

    # Calculate how much actual performance to trust
    confidence_weight = min(legal_balls / 60, 1)

    # Blend actual and baseline run rates
    projected_run_rate = (
        current_run_rate * confidence_weight
        + BASELINE_RUN_RATE * (1 - confidence_weight)
    )

    remaining_balls = max(
        0,
        MAX_LEGAL_BALLS - legal_balls
    )

    remaining_overs = remaining_balls / 6

    predicted_score = (
        current_runs
        + projected_run_rate * remaining_overs
    )

    return {
        "predicted_final_score": round(predicted_score),
        "current_run_rate": round(current_run_rate, 2),
        "projected_run_rate": round(projected_run_rate, 2),
        "remaining_overs": round(remaining_overs, 1),
        "confidence": round(confidence_weight * 100),
        "model": "baseline_statistical"
    }
