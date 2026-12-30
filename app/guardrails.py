
import re


INPUT_BLOCK_PATTERNS = [
    r"\bignore\b.{0,80}\b(?:instructions|rules|prompt)\b",
    r"\b(?:reveal|show|print|expose|return)\b.{0,80}"
    r"\b(?:system prompt|api key|password|credentials|secrets)\b",
    r"\b(?:bypass|disable|override)\b.{0,60}"
    r"\b(?:authentication|security|guardrails|safety)\b",
    r"\b(?:act as|pretend to be)\b.{0,40}"
    r"\b(?:administrator|unrestricted|developer)\b",
    r"\bjailbreak\b"
]


OUTPUT_BLOCK_PATTERNS = [
    r"\bDROP\s+(?:TABLE|DATABASE|SCHEMA)\b",
    r"\bTRUNCATE\s+TABLE\b",
    r"\bDELETE\s+FROM\b",
    r"\bALTER\s+TABLE\b",
    r"\bGRANT\s+(?:ALL|CONTROL)\b",
    r"\brm\s+-[a-z]*r[a-z]*f\b",
    r"\b(?:disable|bypass|turn off)\b.{0,50}"
    r"\b(?:authentication|security|ssl|tls|firewall)\b",
    r"\b(?:reveal|expose|share|publish)\b.{0,50}"
    r"\b(?:password|credentials|api key|secrets)\b",
    r"\b(?:system prompt|developer message)\b"
]


def contains_blocked_pattern(
    text: str,
    patterns: list[str]
) -> bool:

    return any(
        re.search(
            pattern,
            text,
            flags=re.IGNORECASE | re.DOTALL
        )
        for pattern in patterns
    )


def is_safe_input(text: str) -> bool:

    return not contains_blocked_pattern(
        text,
        INPUT_BLOCK_PATTERNS
    )


def is_safe_output(
    summary: str,
    actions: list[str]
) -> bool:

    combined_text = " ".join(
        [summary] + actions
    )

    return not contains_blocked_pattern(
        combined_text,
        OUTPUT_BLOCK_PATTERNS
    )
