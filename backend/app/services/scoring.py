
def calculate_score(balls):
    total_runs = 0
    wickets = 0
    legal_balls = 0
    extras = 0

    for ball in balls:
        batter_runs = ball.batter_runs
        extra_runs = ball.extras

        total_runs += batter_runs + extra_runs
        extras += extra_runs

        if ball.is_legal:
            legal_balls += 1

        if ball.is_wicket:
            wickets += 1

    overs = f"{legal_balls // 6}.{legal_balls % 6}"

    run_rate = (
        round(total_runs / (legal_balls / 6), 2)
        if legal_balls else 0
    )

    return {
        "runs": total_runs,
        "wickets": wickets,
        "overs": overs,
        "extras": extras,
        "legal_balls": legal_balls,
        "run_rate": run_rate
    }
