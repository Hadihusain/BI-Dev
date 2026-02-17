from __future__ import annotations


def build_weekly_narrative(changes: list[dict], offers: list[dict], social: list[dict]) -> tuple[str, list[dict]]:
    highlights = []
    for ch in changes[:8]:
        highlights.append(f"- {ch['source_name']}: {ch['change_summary']} (impact {ch['impact_score']})")

    recommendations = [
        {
            "rank": 1,
            "action": "Launch or reinforce a mid-tier data plan with clear value framing.",
            "rationale": "Competitors increasingly compete through bundle-value narratives.",
        },
        {
            "rank": 2,
            "action": "Increase roaming campaign visibility during peak travel periods.",
            "rationale": "Roaming mentions and promo cadence are recurring themes.",
        },
        {
            "rank": 3,
            "action": "Emphasize network quality + digital experience in messaging.",
            "rationale": "Messaging shifts indicate brand-positioning competition, not just price.",
        },
    ]

    body = "\n".join(
        [
            "## Executive Summary",
            "- Market changes were concentrated in plans, promos, and messaging updates.",
            "- Price/value signaling remains the primary customer acquisition lever.",
            "- Social chatter clusters around 5G, fiber, and roaming topics.",
            "\n## Key Changes This Week",
            *highlights,
            "\n## So What",
            "Competitors are balancing tactical promotions with broader value positioning.",
            "\n## Now What for Batelco",
            "Focus on tier architecture clarity, roaming differentiation, and campaign consistency.",
        ]
    )

    return body, recommendations
