"""
Generates a starter task list for a case. Deterministic rather than
LLM-generated for the same reason as the evidence checklist: "collect the
missing evidence" and "follow up if no response" are standard regardless of
case specifics, so an LLM call here would add latency/cost without producing
a meaningfully better list. The AI-generated parts of the case (drafts,
guidance) are where generation actually earns its keep.
"""


def generate_default_tasks(
    missing_evidence_labels: list[str],
    has_complaint_draft: bool,
    is_urgent: bool,
) -> list[dict[str, str]]:
    tasks: list[dict[str, str]] = []

    for label in missing_evidence_labels:
        tasks.append({"title": f"Collect: {label}", "description": ""})

    if not has_complaint_draft:
        tasks.append(
            {
                "title": "Generate and review your complaint draft",
                "description": "Go to the Drafts tab and generate a complaint letter or email once your facts and evidence are in place.",
            }
        )

    if is_urgent:
        tasks.append(
            {
                "title": "Send your complaint soon — this case is marked urgent",
                "description": "Aim to send the drafted complaint within the next 2-3 days.",
            }
        )

    tasks.append(
        {
            "title": "Follow up if there's no response",
            "description": "If you don't hear back within about 7 days of sending your complaint, send a polite follow-up.",
        }
    )

    return tasks
