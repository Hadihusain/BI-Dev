from __future__ import annotations

import re
from bs4 import BeautifulSoup


NOISE_PATTERNS = [
    re.compile(r"cookie", re.IGNORECASE),
    re.compile(r"accept all", re.IGNORECASE),
    re.compile(r"last updated", re.IGNORECASE),
]


def clean_html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "footer", "nav"]):
        tag.decompose()

    text = "\n".join(s.strip() for s in soup.stripped_strings)
    lines = [ln for ln in text.splitlines() if ln.strip()]
    filtered = [ln for ln in lines if not any(p.search(ln) for p in NOISE_PATTERNS)]
    normalized = re.sub(r"\s+", " ", "\n".join(filtered)).strip()
    return normalized
