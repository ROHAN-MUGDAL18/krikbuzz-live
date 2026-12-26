
def generate_ball_commentary(
    team_a: str,
    team_b: str,
    ball: dict,
    score: dict
) -> str:
    """Generate deterministic, fact-based cricket commentary."""

    delivery_label = (
        f"{ball['over_number']}.{ball['ball_number']}"
    )

    runs = ball["batter_runs"]
    extras = ball["extras"]
    total = score["total_runs"]
    wickets = score["wickets"]
    overs = score["overs"]

    if ball["is_wicket"]:
        event = "A wicket falls"

    elif ball["extra_type"] == "wide":
        event = f"A wide adds {extras} extra run(s)"

    elif ball["extra_type"] == "no_ball":
        event = f"A no-ball adds {extras} extra run(s)"

    elif runs == 6:
        event = "The batter smashes a six"

    elif runs == 4:
        event = "The batter hits a four"

    elif runs == 0:
        event = "Dot ball"

    else:
        event = f"The batter takes {runs} run(s)"

    commentary = (
        f"{delivery_label}: {event}. "
        f"{team_a} are {total}/{wickets} "
        f"after {overs} overs."
    )

    return commentary
