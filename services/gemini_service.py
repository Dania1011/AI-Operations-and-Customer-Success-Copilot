
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def generate_text(prompt: str) -> dict:
    """Generate text using Gemini with retry handling."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return {
            "success": False,
            "message": "Gemini API key not found.",
            "text": ""
        }

    if not prompt or not prompt.strip():
        return {
            "success": False,
            "message": "Prompt cannot be empty.",
            "text": ""
        }

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.8-flash"
    )

    try:
        client = genai.Client(api_key=api_key)

        delays = [2, 5, 10]

        for attempt in range(4):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )

                generated_text = response.text

                if not generated_text:
                    return {
                        "success": False,
                        "message": "Gemini returned an empty response.",
                        "text": ""
                    }

                return {
                    "success": True,
                    "message": "Gemini response generated successfully.",
                    "text": generated_text.strip(),
                    "model": model_name
                }

            except Exception as error:

                error_message = str(error)

                if "503" in error_message or "UNAVAILABLE" in error_message:
                    if attempt < 3:
                        time.sleep(delays[attempt])
                        continue

                return {
                    "success": False,
                    "message": f"Gemini API error: {error_message}",
                    "text": ""
                }

    except Exception as error:
        return {
            "success": False,
            "message": f"Gemini connection error: {str(error)}",
            "text": ""
        }
