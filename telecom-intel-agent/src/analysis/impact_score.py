from __future__ import annotations


def baseline_impact_score(summary: str) -> tuple[int, list[str]]:
    score = 0
    reasons: list[str] = []
    s = summary.lower()

    if "price" in s and any(k in s for k in ["down", "decrease", "reduced", "same price more"]):
        score += 30
        reasons.append("Price decrease or more value at same price (+30)")
    if any(k in s for k in ["flagship", "new unlimited", "new plan launch"]):
        score += 25
        reasons.append("New flagship plan (+25)")
    if any(k in s for k in ["limited", "offer", "promo", "promotion"]):
        score += 15
        reasons.append("Limited-time promo (+15)")
    if any(k in s for k in ["campaign", "reposition", "messaging shift"]):
        score += 10
        reasons.append("Major messaging shift (+10)")

    if score == 0:
        score = 2
        reasons.append("Only minor wording (+2)")

    return min(score, 100), reasons
