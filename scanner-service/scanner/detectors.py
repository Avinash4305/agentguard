"""Finds personal data (PII) and secrets inside API response text.

Only the TYPE and COUNT of findings are returned for PII. Secret values are used
internally for de-duplication and must never be printed, logged or written to reports.
"""
import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
# Indian-style mobile numbers (10 digits starting 6-9), optional +country code
PHONE = re.compile(r"(?<!\d)(?:\+\d{1,3}[-\s]?)?[6-9]\d{9}(?!\d)")
# 13-19 digits, optionally separated by spaces or dashes. Validated with the Luhn check below.
CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")

JWT = re.compile(r"eyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]{5,}")
SECRET_SPECIFIC = [
    ("stripe_key", re.compile(r"sk_(?:live|test)_[A-Za-z0-9]{16,}")),
    ("aws_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github_token", re.compile(r"ghp_[A-Za-z0-9]{36}")),
]
# e.g.  "api_key": "abcd1234efgh"   or   password = 'hunter2hunter2'
SECRET_GENERIC = re.compile(
    r"""(?i)(?:api[_-]?key|secret|password|passwd|token)["']?\s*[:=]\s*["']([^"']{8,})["']""")


def luhn_ok(number: str) -> bool:
    """Luhn checksum: real card numbers pass it, random digit strings usually fail."""
    digits = [int(d) for d in number]
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def scan_text(text: str) -> dict:
    """Returns {"pii": {"email": n, ...}, "secrets": {secret_value: kind}}."""
    text = text or ""
    pii = {}

    n = len(EMAIL.findall(text))
    if n:
        pii["email"] = n

    n = len(PHONE.findall(text))
    if n:
        pii["phone"] = n

    cards = 0
    for m in CARD.finditer(text):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and len(set(digits)) > 1 and luhn_ok(digits):
            cards += 1
    if cards:
        pii["card"] = cards

    secrets = {}
    for kind, pattern in SECRET_SPECIFIC:
        for m in pattern.finditer(text):
            secrets.setdefault(m.group(), kind)
    for m in JWT.finditer(text):
        secrets.setdefault(m.group(), "jwt")
    for m in SECRET_GENERIC.finditer(text):
        secrets.setdefault(m.group(1), "generic_secret")

    return {"pii": pii, "secrets": secrets}