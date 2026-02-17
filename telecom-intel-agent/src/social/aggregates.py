from __future__ import annotations

from src.db import SocialPostAgg


def persist_social_aggregates(session, rows: list[dict]) -> int:
    for row in rows:
        session.add(
            SocialPostAgg(
                platform=row["platform"],
                brand=row["brand"],
                date=row["date"],
                mentions_count=row["mentions_count"],
                top_hashtags=row["hashtags"],
                top_topics=row["topics"],
                sentiment_score=row["sentiment_score"],
                examples_urls=row["examples_urls"],
            )
        )
    session.commit()
    return len(rows)
