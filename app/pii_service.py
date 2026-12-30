
import re


PII_PATTERNS = {
    "SECRET": (
        r"""(?i)\b(?:password|passwd|pwd|api[_ -]?key|"""
        r"""access[_ -]?token|secret|authorization)"""
        r"""\s*[:=]\s*(?:bearer\s+)?"""
        r"""(?:"[^"]*"|'[^']*'|[^\s,;]+)"""
    ),
    "CONNECTION_CREDENTIALS": (
        r"(?i)\b[a-z][a-z0-9+.-]*://"
        r"[^/\s@]+@"
    ),
    "BEARER_TOKEN": (
        r"(?i)\bbearer\s+[a-z0-9._~+/=-]+"
    ),
    "API_TOKEN": (
        r"\b(?:gsk_|sk-|ghp_|github_pat_)"
        r"[A-Za-z0-9_-]{10,}\b"
    ),
    "EMAIL": (
        r"\b[A-Za-z0-9._%+-]+@"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "IP_ADDRESS": (
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
    ),
    "CARD_NUMBER": (
        r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
    ),
    "PHONE_NUMBER": (
        r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?"
        r"(?:\(?\d{2,4}\)?[-.\s]?)"
        r"\d{3,4}[-.\s]?\d{4}(?!\w)"
    ),
    "PERSONAL_IDENTIFIER": (
        r"(?i)\b(?:username|user_id|customer_id|"
        r"employee_id|nic|passport|full_name)"
        r"""\s*[:=]\s*(?:"[^"]*"|'[^']*'|[^\s,;]+)"""
    )
}


def mask_pii(text: str) -> tuple[str, list[str]]:

    masked_text = text
    detected_types = []

    for pii_type, pattern in PII_PATTERNS.items():

        masked_text, count = re.subn(
            pattern,
            f"[REDACTED_{pii_type}]",
            masked_text
        )

        if count > 0:
            detected_types.append(pii_type)

    return masked_text, detected_types
