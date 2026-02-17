from __future__ import annotations

import re

from src.crawler.extract import extract_price_and_duration

OFFER_RE = re.compile(r"(offer|promo|promotion|limited)", re.IGNORECASE)


def extract_offers(cleaned_text: str) -> list[dict]:
    snippets = re.split(r"(?<=[\.!?])\s+", cleaned_text)
    rows = []
    for snip in snippets:
        if OFFER_RE.search(snip):
            fact = extract_price_and_duration(snip)
            rows.append(
                {
                    "category": "offer",
                    "plan_name": snip[:120],
                    "price": fact.price,
                    "currency": fact.currency,
                    "duration": fact.duration,
                    "features": {},
                    "terms": {},
                }
            )
    return rows
