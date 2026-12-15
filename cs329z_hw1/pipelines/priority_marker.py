import json
from pathlib import Path
from cs329z_hw1.types import Email, LMCallable

VALID_CATEGORIES = {"urgent", "normal", "ignore"}
PROMPT_PATH = Path(__file__).parent / "prompt" / "priority_prompt.md"

def get_priority_marker(email: Email, lm: LMCallable) -> dict:
    """
    Get the priority marker for a given email using OpenRouter API.

    Args:
        email (Email): The input email for which to get the priority marker.
        lm (LMCallable): The language model instance to use for generating the priority marker.
    """

    messages = [
        {
            "role": "system",
            "content": PROMPT_PATH.read_text(encoding="utf-8")
        },
        {
            "role": "user",
            "content": json.dumps(email, ensure_ascii=False, indent=2)
        }
    ]

    return lm_response_analysis(lm(messages))


def lm_response_analysis(lm_response_text: str) -> dict:
    """Parse and validate the LLM response while preserving valid fields."""

    response = {"category": "unknown", "reason": ""}
    errors = []

    try:
        data = json.loads(lm_response_text)
    except json.JSONDecodeError:
        response["reason"] = "Invalid JSON response."
        return response

    if not isinstance(data, dict):
        response["reason"] = "Expected a JSON dictionary."
        return response

    # Validate category
    category = data.get("category")

    if "category" not in data:
        errors.append("Missing 'category' key.")
    elif not isinstance(category, str):
        errors.append("'category' is not a string.")
    elif category.strip() not in VALID_CATEGORIES:
        errors.append(f"Invalid category: {category!r}.")
    else:
        response["category"] = category.strip()

    # Validate reason
    reason = data.get("reason")

    if "reason" not in data:
        errors.append("Missing 'reason' key.")
    elif not isinstance(reason, str):
        errors.append("'reason' is not a string.")
    elif not reason.strip():
        errors.append("'reason' is empty.")
    else:
        response["reason"] = reason.strip()

    # Combine validation errors and valid reason
    if errors:
        response["reason"] = "\n".join(
            ["Invalid response from the language model."]
            + errors
            + ([response["reason"]] if response["reason"] else [])
        )

    return response