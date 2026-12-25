
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Load environment variables from backend/.env
BASE_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE)

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from backend/.env")

# Create Gemini client
client = genai.Client(api_key=API_KEY)


def generate_ai_response(prompt: str) -> str:
    """
    Generate a response using Google Gemini.
    """

    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty")

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response")

    return response.text.strip()
