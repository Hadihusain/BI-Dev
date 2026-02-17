from __future__ import annotations

import difflib
from typing import Any

from src.diff.noise_filter import is_noise_line


def compute_diff(before: str, after: str) -> dict[str, Any]:
    before_lines = [ln for ln in before.splitlines() if not is_noise_line(ln)]
    after_lines = [ln for ln in after.splitlines() if not is_noise_line(ln)]

    matcher = difflib.SequenceMatcher(None, before_lines, after_lines)
    delta = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        delta.append(
            {
                "tag": tag,
                "before": before_lines[i1:i2],
                "after": after_lines[j1:j2],
            }
        )

    return {"changes": delta, "change_count": len(delta), "ratio": matcher.ratio()}
