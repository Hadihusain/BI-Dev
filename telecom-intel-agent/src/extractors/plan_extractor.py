from __future__ import annotations

import re

from src.crawler.extract import extract_price_and_duration

PLAN_SENTENCE_RE = re.compile(r"\b(plan|bundle|package|prepaid|postpaid|fiber)\b", re.IGNORECASE)


def extract_plans(cleaned_text: str) -> list[dict]:
    snippets = re.split(r"(?<=[\.!?])\s+", cleaned_text)
    rows = []
    for snip in snippets:
        if PLAN_SENTENCE_RE.search(snip):
            fact = extract_price_and_duration(snip)
            rows.append(
                {
                    "category": "plan",
                    "plan_name": snip[:120],
                    "price": fact.price,
                    "currency": fact.currency,
                    "duration": fact.duration,
                    "features": {},
                    "terms": {},
                }
            )
    return rows
