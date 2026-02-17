from __future__ import annotations

from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader


def render_weekly_report(
    template_dir: Path,
    output_path: Path,
    period_start: datetime,
    period_end: datetime,
    changes: list[dict],
    offers: list[dict],
    social: list[dict],
    recommendations: list[dict],
) -> str:
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("weekly_report.md.j2")

    summary_bullets = [
        "Tracked competitor website changes with evidence-linked snapshots.",
        "Detected pricing/promo/product moves and assigned impact scores.",
        "Combined web changes with public social trend aggregates.",
        "Generated ranked recommendations for Batelco with rationale.",
        "Exported dashboard-ready datasets for BI consumption.",
    ]

    themes = ["Value-for-money", "5G and fiber positioning", "Promo urgency messaging"]
    gaps = [
        "Potential mid-tier plan gap versus competitor tiering cadence.",
        "Roaming proposition differentiation opportunity.",
        "Campaign frequency gap in selected segments.",
    ]
    evidence_links = sorted({c["url"] for c in changes})[:25]

    content = template.render(
        period_start=period_start.date(),
        period_end=period_end.date(),
        summary_bullets=summary_bullets,
        changes=changes,
        offers=offers,
        themes=themes,
        social=social,
        gaps=gaps,
        recommendations=recommendations,
        evidence_links=evidence_links,
    )
    output_path.write_text(content)
    return content
