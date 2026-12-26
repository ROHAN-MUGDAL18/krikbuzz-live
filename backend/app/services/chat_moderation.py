
from app.services.ai_service import generate_ai_response


def moderate_chat_message(message: str) -> bool:
    """
    Returns True if the message is safe.
    Returns False if it should be blocked.
    """

    prompt = f"""
You are a strict chat moderation system for a live cricket platform.

Review this user message:
{message!r}

Block messages containing:
- Hate speech or targeted harassment
- Threats or encouragement of violence
- Sexual or explicit content
- Serious abusive or discriminatory language
- Spam or malicious content

Allow:
- Normal cricket discussions
- Friendly jokes
- Respectful disagreements
- Ordinary criticism

Return ONLY one word:
SAFE or BLOCK
"""

    try:
        result = generate_ai_response(prompt)
        decision = result.strip().upper()

        return decision == "SAFE"

    except Exception:
        # Fail closed if AI moderation is unavailable
        return False
