from __future__ import annotations

from src.analysis.classifier import classify_change


def summarize_change(before_text: str, after_text: str, entities: dict, url: str) -> dict:
    """Deterministic fallback summarizer; replace with LLM call as needed."""
    before_short = before_text[:220].replace("\n", " ")
    after_short = after_text[:220].replace("\n", " ")
    summary = f"Page changed at {url}. Before: {before_short} ... After: {after_short} ..."
    return {
        "summary_bullets": [summary],
        "classification": classify_change(summary),
        "key_numbers": {k: v for k, v in entities.items() if v is not None},
    }
