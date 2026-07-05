import json
import os

from dotenv import load_dotenv
from google import genai

from app.agent.prompts import SYSTEM_PROMPT, TOOL_SELECTION_PROMPT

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


def _extract_json_object(text: str) -> dict:
    """
    Extract a JSON object from model text.

    The prompt asks the model to return only JSON, but this function
    makes the code more robust if the model adds extra text by mistake.
    """
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise ValueError(f"No JSON object found in model output: {text}")

    return json.loads(text[start : end + 1])


def select_tool_with_llm(user_message: str, today: str) -> dict:
    """
    Ask the LLM to choose one tool and arguments.

    This does not execute the tool.
    It only returns the selected tool call.
    """
    if not is_llm_enabled():
        return {
            "tool_name": "unknown",
            "arguments": {},
        }

    client = get_client()

    prompt = (
        TOOL_SELECTION_PROMPT
        + "\n\nUser message:\n"
        + user_message
        + "\n\nSimulated today date:\n"
        + today
    )

    response = client.models.generate_content(
        model=get_model_name(),
        contents=prompt,
    )

    if not response.text:
        return {
            "tool_name": "unknown",
            "arguments": {},
        }

    return _extract_json_object(response.text)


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