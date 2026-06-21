from __future__ import annotations

import re

SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|token|secret|password|passwd|credential)\s*[:=]\s*['\"]?[^'\"\s]+"),
    re.compile(r"(?i)(bearer)\s+[a-z0-9._\-]+"),
    re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
]


def redact(text: object) -> str:
    value = "" if text is None else str(text)
    for pattern in SECRET_PATTERNS:
        value = pattern.sub("[REDACTED]", value)
    return value


def contains_secret(text: object) -> bool:
    value = "" if text is None else str(text)
    return any(pattern.search(value) for pattern in SECRET_PATTERNS)

