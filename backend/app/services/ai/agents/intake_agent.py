from app.services.ai.json_utils import LLMJsonParseError, parse_json_response
from app.services.ai.provider import LLMProvider
from app.services.ai.prompts.intake_prompts import INTAKE_SYSTEM_PROMPT, build_intake_user_prompt


class IntakeAgentResult:
    def __init__(self, extracted_facts: dict[str, str], reply: str, is_complete: bool):
        self.extracted_facts = extracted_facts
        self.reply = reply
        self.is_complete = is_complete


class IntakeAgent:
    """
    Combines the "Intake" and "Clarification" responsibilities from the
    architecture doc into one agent: on every turn it extracts whatever new
    facts it can find and decides the single most useful next question.
    Splitting these into two separate LLM calls per turn would double latency
    and cost for no practical benefit at this stage — the prompt already
    encodes both responsibilities as a single structured task.
    """

    def __init__(self, provider: LLMProvider):
        self._provider = provider

    def run(
        self,
        case_title: str,
        case_description: str,
        known_facts: dict[str, str],
        conversation_history: list[dict[str, str]],
        latest_message: str,
    ) -> IntakeAgentResult:
        user_prompt = build_intake_user_prompt(
            case_title=case_title,
            case_description=case_description,
            known_facts=known_facts,
            conversation_history=conversation_history,
            latest_message=latest_message,
        )

        messages = [
            {"role": "system", "content": INTAKE_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        # Short, terse user replies (a single number, "yes", etc.) occasionally
        # cause the model to break out of strict JSON. One corrective retry,
        # explicitly pointing at the bad output, resolves this far more often
        # than failing the whole turn outright.
        try:
            raw = self._provider.complete(messages=messages, temperature=0.2)
            parsed = parse_json_response(raw)
        except LLMJsonParseError:
            correction_messages = messages + [
                {"role": "assistant", "content": raw},
                {
                    "role": "user",
                    "content": (
                        "That wasn't valid JSON. Respond again with ONLY the JSON object described "
                        "in the system prompt — no extra text, no markdown fences."
                    ),
                },
            ]
            raw_retry = self._provider.complete(messages=correction_messages, temperature=0.1)
            parsed = parse_json_response(raw_retry)  # let this raise if it fails twice

        return IntakeAgentResult(
            extracted_facts=parsed.get("extracted_facts", {}) or {},
            reply=parsed.get("reply", "").strip(),
            is_complete=bool(parsed.get("is_complete", False)),
        )
