import json
import os

from dotenv import load_dotenv
from google import genai

from app.agent.prompts import SYSTEM_PROMPT

load_dotenv()


def is_llm_enabled() -> bool:
    """
    Return True if the LLM layer is enabled.

    This allows the project to run even without an API key.
    """
    return os.getenv("ENABLE_LLM", "false").lower() == "true"


def get_model_name() -> str:
    """
    Return the configured Gemini model name.
    """
    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def get_client() -> genai.Client:
    """
    Create a Gemini client.

    The SDK reads GEMINI_API_KEY from the environment.
    """
    return genai.Client()


def generate_manager_answer(
    user_message: str,
    intent: str,
    structured_data: dict | list | None,
    sources: list[str],
    fallback_answer: str,
) -> str:
    """
    Generate a manager-facing answer using Gemini.

    The LLM receives:
    - the user's original message
    - the detected intent
    - structured backend data
    - sources
    - the deterministic fallback answer

    If the LLM is disabled or fails, return the fallback answer.
    """
    if not is_llm_enabled():
        return fallback_answer

    try:
        client = get_client()

        payload = {
            "user_message": user_message,
            "intent": intent,
            "structured_data": structured_data,
            "sources": sources,
            "fallback_answer": fallback_answer,
        }

        prompt = (
            SYSTEM_PROMPT
            + "\n\nWrite a manager-facing answer based only on this JSON data:\n\n"
            + json.dumps(payload, indent=2)
        )

        response = client.models.generate_content(
            model=get_model_name(),
            contents=prompt,
        )

        if not response.text:
            return fallback_answer

        return response.text

    except Exception as exc:
        return (
            fallback_answer
            + "\n\n"
            + f"[LLM fallback used because answer generation failed: {exc}]"
        )