"""Small wrapper around the Gemini API.

The key is read from a .env file (never from the code, never committed to GitHub).
"""

import os

from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash"


class LLMNotConfigured(Exception):
    """Raised when there is no API key, so the app can fall back to templates."""


def get_model_name():
    return os.getenv("GEMINI_MODEL", DEFAULT_MODEL)


def ask_gemini(prompt, json_output=False):
    """Send one prompt to Gemini and return the answer as text."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise LLMNotConfigured("GEMINI_API_KEY is not set. Add it to the .env file.")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    config = types.GenerateContentConfig(
        temperature=0,
        response_mime_type="application/json" if json_output else "text/plain",
    )
    response = client.models.generate_content(
        model=get_model_name(), contents=prompt, config=config
    )
    return response.text