import json
import re


class LLMJsonParseError(ValueError):
    pass


def parse_json_response(raw_text: str) -> dict:
    """
    LLMs asked for "JSON only" still sometimes wrap it in ```json fences or add
    a stray sentence before/after. This strips the common wrappers and falls
    back to extracting the first {...} block before giving up.
    """
    text = raw_text.strip()

    # Strip ```json ... ``` or ``` ... ``` fences
    fence_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    if fence_match:
        text = fence_match.group(1).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Fallback: grab the first balanced-looking {...} block
    brace_match = re.search(r"\{.*\}", text, re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    raise LLMJsonParseError(f"Could not parse JSON from model response: {raw_text[:300]!r}")
