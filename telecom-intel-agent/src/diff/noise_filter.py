from __future__ import annotations

import re

NOISE_RULES = [
    re.compile(r"last updated", re.IGNORECASE),
    re.compile(r"utm_[a-z]+", re.IGNORECASE),
    re.compile(r"session", re.IGNORECASE),
]


def is_noise_line(line: str) -> bool:
    return any(rule.search(line) for rule in NOISE_RULES)
