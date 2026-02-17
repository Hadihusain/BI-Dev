from __future__ import annotations


def classify_change(summary: str) -> str:
    s = summary.lower()
    if any(x in s for x in ["price", "bhd", "bd"]):
        return "pricing"
    if any(x in s for x in ["plan", "bundle", "package"]):
        return "new_product"
    if any(x in s for x in ["offer", "promo", "limited"]):
        return "promo"
    if any(x in s for x in ["coverage", "5g", "fiber"]):
        return "coverage"
    if any(x in s for x in ["partner", "partnership"]):
        return "partnership"
    return "messaging"
