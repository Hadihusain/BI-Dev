from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class ExtractedFact:
    plan_name: str | None = None
    price: float | None = None
    currency: str | None = None
    duration: str | None = None


PRICE_RE = re.compile(r"(BHD|BD|USD|\$)\s?([0-9]+(?:\.[0-9]{1,2})?)", re.IGNORECASE)
DURATION_RE = re.compile(r"(\d+)\s*(day|days|month|months|year|years)", re.IGNORECASE)


def extract_price_and_duration(text: str) -> ExtractedFact:
    price_match = PRICE_RE.search(text)
    duration_match = DURATION_RE.search(text)
    price = float(price_match.group(2)) if price_match else None
    currency = price_match.group(1).upper() if price_match else None
    duration = f"{duration_match.group(1)} {duration_match.group(2)}" if duration_match else None
    return ExtractedFact(price=price, currency=currency, duration=duration)
