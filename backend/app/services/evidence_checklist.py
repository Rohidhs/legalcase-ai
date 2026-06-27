"""
Expected-evidence checklists per category. These are deterministic and
hand-curated rather than LLM-generated: the list of "documents a salary
dispute typically needs" doesn't change case-to-case, so generating it with
an LLM would add latency and a small chance of an inconsistent/wrong list for
zero benefit. The Evidence Analysis Agent's job is just to classify each
*uploaded* document against this fixed list.
"""

EVIDENCE_CHECKLISTS: dict[str, list[tuple[str, str]]] = {
    # (document_category key, human-readable label)
    "Consumer": [
        ("purchase_invoice", "Purchase invoice or receipt"),
        ("payment_proof", "Payment proof (card/UPI/bank transaction)"),
        ("product_photos", "Photos showing the damage/defect"),
        ("seller_communication", "Chat or email with the seller/platform"),
    ],
    "Cyber": [
        ("transaction_proof", "Transaction or payment proof"),
        ("scam_message_screenshot", "Screenshot of the scam/phishing message"),
        ("bank_statement", "Bank or UPI statement showing the loss"),
        ("id_proof", "Government ID proof"),
    ],
    "Employment": [
        ("appointment_letter", "Appointment or offer letter"),
        ("salary_slip", "Salary slips"),
        ("employer_communication", "Chat or email with employer/HR"),
        ("bank_statement", "Bank statement showing salary credits"),
    ],
    "Rental": [
        ("rental_agreement", "Rental/lease agreement"),
        ("deposit_payment_proof", "Proof of deposit payment"),
        ("vacating_proof", "Proof of vacating (handover note, photos, etc.)"),
        ("landlord_communication", "Chat or email with the landlord"),
    ],
}

# Categories not yet covered fall back to this generic list rather than an
# empty checklist.
GENERIC_CHECKLIST: list[tuple[str, str]] = [
    ("supporting_document", "Any document supporting your claim"),
    ("communication_record", "Chat, email, or call record related to the issue"),
    ("payment_proof", "Payment or transaction proof, if money is involved"),
]


def get_checklist(category_name: str | None) -> list[tuple[str, str]]:
    if category_name and category_name in EVIDENCE_CHECKLISTS:
        return EVIDENCE_CHECKLISTS[category_name]
    return GENERIC_CHECKLIST


def all_known_document_categories() -> list[str]:
    """Every document_category key the Evidence Analysis Agent is allowed to choose from."""
    keys = {key for checklist in EVIDENCE_CHECKLISTS.values() for key, _ in checklist}
    keys.update(key for key, _ in GENERIC_CHECKLIST)
    keys.add("other")
    return sorted(keys)


def allowed_categories_for(category_name: str | None) -> list[str]:
    """
    Categories the Evidence Analysis Agent should choose from for a given case.
    Scoped to the case's own checklist (plus the generic fallback items and
    "other") rather than every category's keys — without this, a document in
    a Rental case could get classified as "salary_slip" just because that key
    exists somewhere in the global list, which is never useful. When the
    case hasn't been classified yet, the agent gets the full union since
    there's no category to scope to.
    """
    if not category_name:
        return all_known_document_categories()
    checklist_keys = {key for key, _ in get_checklist(category_name)}
    checklist_keys.update(key for key, _ in GENERIC_CHECKLIST)
    checklist_keys.add("other")
    return sorted(checklist_keys)


def compute_missing(category_name: str | None, found_categories: set[str]) -> list[dict[str, str]]:
    """Returns checklist items not yet covered by any uploaded/classified document."""
    checklist = get_checklist(category_name)
    return [
        {"key": key, "label": label}
        for key, label in checklist
        if key not in found_categories
    ]
