
from app.services.ai_service import generate_ai_response


def answer_match_question(question: str, match: dict) -> str:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty")

    if len(question) > 500:
        raise ValueError("Question is too long")

    match_context = f"""
Verified live cricket match information:

Team A: {match.get('team_a')}
Team B: {match.get('team_b')}
Current score: {match.get('total_runs')}/{match.get('wickets')}
Overs completed: {match.get('overs')}
Legal balls: {match.get('legal_balls')}
Current run rate: {match.get('run_rate')}
Extras: {match.get('extras')}
Match status: {match.get('status')}
"""

    prompt = f"""
You are Krikbuzz Live's AI cricket assistant.

Answer the fan's question using ONLY the verified match
information supplied below.

MATCH DATA:
{match_context}

FAN QUESTION:
{question}

RULES:
1. Never invent scores, players, statistics or match events.
2. Never assume information that is not provided.
3. If the match data does not contain the answer, say so.
4. Clearly distinguish current facts from predictions.
5. Keep answers concise and easy to understand.
6. Do not change any verified match figures.

Return only the answer.
"""

    return generate_ai_response(prompt)
