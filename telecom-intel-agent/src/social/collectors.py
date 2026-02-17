from __future__ import annotations

from datetime import date


def collect_public_social_stub() -> list[dict]:
    """Placeholder: replace with official platform API collectors."""
    today = date.today()
    return [
        {
            "platform": "x",
            "brand": "batelco",
            "date": today,
            "mentions_count": 42,
            "hashtags": ["#batelco", "#bahrain", "#5G"],
            "topics": ["5g", "fiber", "roaming"],
            "sentiment_score": 0.22,
            "examples_urls": ["https://x.com/example/status/1"],
        }
    ]
