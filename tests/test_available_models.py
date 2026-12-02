
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("Gemini API key not found.")

client = genai.Client(api_key=api_key)

print("\nAVAILABLE GEMINI MODELS")
print("-----------------------")

count = 0

for model in client.models.list():

    supported_actions = getattr(
        model,
        "supported_actions",
        []
    ) or []

    if "generateContent" in supported_actions:

        print("Model:", model.name)
        print("Display name:", model.display_name)
        print("Supported actions:", supported_actions)
        print("-----------------------")

        count += 1

print("\nTotal models supporting text generation:", count)
