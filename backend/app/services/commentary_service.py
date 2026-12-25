
from app.services.ai_service import generate_ai_response


def generate_ball_commentary(
    team_a: str,
    team_b: str,
    ball: dict,
    score: dict
) -> str:
    """
    Generate short commentary using actual match and delivery data.
    """

    if ball["is_wicket"]:
        event = "A wicket has fallen."
    elif ball["extras"] > 0:
        event = f"An extra delivery occurred: {ball['extra_type']}."
    elif ball["batter_runs"] == 6:
        event = "The batter scored six runs."
    elif ball["batter_runs"] == 4:
        event = "The batter scored four runs."
    elif ball["batter_runs"] == 0:
        event = "The delivery resulted in zero runs."
    else:
        event = f"The batter scored {ball['batter_runs']} runs."

    prompt = f"""
You are the official AI cricket commentator for Krikbuzz Live.

Generate one exciting, concise commentary sentence for the latest delivery.

Use ONLY these verified match facts:

Teams: {team_a} vs {team_b}
Latest delivery: {ball['over_number'] + 1}.{ball['ball_number']}
Event: {event}
Batter runs: {ball['batter_runs']}
Extras: {ball['extras']}
Extra type: {ball['extra_type']}
Total runs on this delivery: {ball['total_runs']}
Current score: {score['total_runs']}/{score['wickets']}
Overs completed: {score['overs']}
Current run rate: {score['run_rate']}
Match status: {score['status']}

Rules:
1. Do not invent player names or statistics.
2. Do not invent bowling or batting details.
3. Do not change any score or delivery information.
4. Do not claim a boundary or wicket unless the facts confirm it.
5. Keep the commentary to one or two short sentences.
6. Sound natural, exciting and professional.
7. Mention the current score when it fits naturally.

Return only the commentary.
"""

    return generate_ai_response(prompt)
