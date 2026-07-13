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
    Return the configured LLM model name.
    """
    return os.getenv("LLM_MODEL", "gemini-2.5-flash")


def get_client() -> genai.Client:
    """
    Create the LLM client.

    Currently backed by Gemini (google-genai). This is the only function
    in the project that references the underlying SDK; swapping providers
    means changing this function's internals, not any of its callers.
    """
    return genai.Client(api_key=os.getenv("LLM_API_KEY"))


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

    Every return path includes "llm_used" so callers know whether the
    selection actually came from the model. If the LLM is enabled but the
    call fails (bad/missing key, network, quota), the exception is caught
    here and reported via "llm_error" instead of crashing the request, so
    the caller can fall back to deterministic tool selection.
    """
    if not is_llm_enabled():
        return {
            "tool_name": "unknown",
            "arguments": {},
            "llm_used": False,
            "llm_error": None,
        }

    try:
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
                "llm_used": True,
                "llm_error": None,
            }

        selection = _extract_json_object(response.text)
        selection["llm_used"] = True
        selection["llm_error"] = None
        return selection

    except Exception as exc:
        return {
            "tool_name": "unknown",
            "arguments": {},
            "llm_used": False,
            "llm_error": str(exc),
        }


def generate_manager_answer(
    user_message: str,
    intent: str,
    structured_data: dict | list | None,
    sources: list[str],
    fallback_answer: str,
) -> tuple[str, str | None]:
    """
    Generate a manager-facing answer using Gemini.

    The LLM receives:
    - the user's original message
    - the detected intent
    - structured backend data
    - sources
    - the deterministic fallback answer

    Returns (answer_text, error). If the LLM is disabled, error is None and
    the fallback answer is returned unchanged. If the call fails, the
    fallback answer is still returned as the text (never raises), and the
    raw error is returned separately instead of being embedded in the
    text -- callers/UIs decide how to surface it instead of it leaking
    into user-facing prose.
    """
    if not is_llm_enabled():
        return fallback_answer, None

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
            return fallback_answer, None

        return response.text, None

    except Exception as exc:
        return fallback_answer, str(exc)