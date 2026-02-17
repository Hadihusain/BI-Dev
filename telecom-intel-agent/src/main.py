from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timedelta
from pathlib import Path

from src.analysis.classifier import classify_change
from src.analysis.impact_score import baseline_impact_score
from src.analysis.llm_summarize import summarize_change
from src.analysis.llm_weekly_report import build_weekly_narrative
from src.config import load_env_config, load_sources
from src.crawler.dynamic_crawler import fetch_dynamic
from src.crawler.extract import extract_price_and_duration
from src.crawler.static_crawler import fetch_static
from src.db import Change, Insight, OfferPlan, Page, Snapshot, SocialPostAgg, init_db
from src.diff.diff_engine import compute_diff
from src.extractors.offer_extractor import extract_offers
from src.extractors.plan_extractor import extract_plans
from src.reporting.report_builder import render_weekly_report
from src.social.aggregates import persist_social_aggregates
from src.social.collectors import collect_public_social_stub


def ensure_dirs(cfg):
    cfg.snapshot_dir.mkdir(parents=True, exist_ok=True)
    cfg.export_dir.mkdir(parents=True, exist_ok=True)


def persist_snapshot_files(cfg, source_name: str, url: str, crawled_at: datetime, raw_html: str, clean_text: str):
    safe = url.replace("https://", "").replace("http://", "").replace("/", "_")[:120]
    stamp = crawled_at.strftime("%Y%m%d%H%M%S")
    html_path = cfg.snapshot_dir / f"{source_name}_{stamp}_{safe}.html"
    txt_path = cfg.snapshot_dir / f"{source_name}_{stamp}_{safe}.txt"
    html_path.write_text(raw_html)
    txt_path.write_text(clean_text)
    return str(html_path), str(txt_path)


def run_crawl(config_path: Path):
    cfg = load_env_config()
    ensure_dirs(cfg)
    Session = init_db(cfg.db_url)
    sources = load_sources(config_path)

    with Session() as session:
        for source in sources:
            for url in source.seed_urls:
                result = fetch_dynamic(str(url), cfg) if source.type == "dynamic" else fetch_static(str(url), source, cfg)
                if result is None:
                    continue

                now = datetime.utcnow()
                page = session.query(Page).filter_by(url=str(url)).one_or_none()
                if not page:
                    page = Page(source_name=source.name, url=str(url), type=source.type)
                    session.add(page)
                    session.flush()

                html_path, txt_path = persist_snapshot_files(cfg, source.name, str(url), now, result.raw_html, result.cleaned_text)
                snap = Snapshot(
                    page_id=page.page_id,
                    crawled_at=now,
                    raw_html_path=html_path,
                    cleaned_text_path=txt_path,
                    cleaned_text_hash=result.cleaned_hash,
                )
                session.add(snap)
                session.flush()

                prev = (
                    session.query(Snapshot)
                    .filter(Snapshot.page_id == page.page_id, Snapshot.snapshot_id != snap.snapshot_id)
                    .order_by(Snapshot.snapshot_id.desc())
                    .first()
                )

                if prev and prev.cleaned_text_hash != snap.cleaned_text_hash:
                    before = Path(prev.cleaned_text_path).read_text()
                    after = result.cleaned_text
                    diff = compute_diff(before, after)
                    fact = extract_price_and_duration(after)
                    summary_obj = summarize_change(before, after, fact.__dict__, str(url))
                    score, reasons = baseline_impact_score(summary_obj["summary_bullets"][0])
                    ch = Change(
                        page_id=page.page_id,
                        before_snapshot_id=prev.snapshot_id,
                        after_snapshot_id=snap.snapshot_id,
                        diff_json={**diff, "impact_reasons": reasons},
                        change_summary=summary_obj["summary_bullets"][0],
                        change_type=classify_change(summary_obj["summary_bullets"][0]),
                        impact_score=float(score),
                    )
                    session.add(ch)

                offers = extract_offers(result.cleaned_text) + extract_plans(result.cleaned_text)
                for o in offers:
                    session.add(
                        OfferPlan(
                            source_name=source.name,
                            url=str(url),
                            category=o["category"],
                            plan_name=o["plan_name"],
                            price=o["price"],
                            currency=o["currency"],
                            duration=o["duration"],
                            features_json=o["features"],
                            terms_json=o["terms"],
                        )
                    )

                page.last_crawled_at = now
                page.content_hash = result.cleaned_hash
                page.status_code = result.status_code
                session.commit()


def export_table_csv(path: Path, rows: list[dict]):
    if not rows:
        return
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def run_social_aggregate():
    cfg = load_env_config()
    Session = init_db(cfg.db_url)
    rows = collect_public_social_stub()
    with Session() as session:
        persist_social_aggregates(session, rows)


def run_weekly_report():
    cfg = load_env_config()
    ensure_dirs(cfg)
    Session = init_db(cfg.db_url)
    end = datetime.utcnow()
    start = end - timedelta(days=7)

    with Session() as session:
        changes_q = session.query(Change, Page).join(Page, Change.page_id == Page.page_id).filter(Change.detected_at >= start).all()
        changes = [
            {
                "change_id": c.change_id,
                "source_name": p.source_name,
                "url": p.url,
                "change_summary": c.change_summary,
                "change_type": c.change_type,
                "impact_score": c.impact_score,
                "detected_at": c.detected_at.isoformat(),
            }
            for c, p in changes_q
        ]

        offers_q = session.query(OfferPlan).filter(OfferPlan.extracted_at >= start).all()
        offers = [
            {
                "source_name": o.source_name,
                "url": o.url,
                "category": o.category,
                "plan_name": o.plan_name,
                "price": o.price,
                "currency": o.currency,
                "duration": o.duration,
            }
            for o in offers_q
        ]

        social_q = session.query(SocialPostAgg).filter(SocialPostAgg.date >= start.date()).all()
        social = [
            {
                "platform": r.platform,
                "brand": r.brand,
                "date": str(r.date),
                "mentions_count": r.mentions_count,
                "top_hashtags": r.top_hashtags,
                "top_topics": r.top_topics,
                "sentiment_score": r.sentiment_score,
                "examples_urls": r.examples_urls,
            }
            for r in social_q
        ]

        narrative_md, recommendations = build_weekly_narrative(changes, offers, social)

        output_md = cfg.export_dir / f"weekly_report_{end.strftime('%Y%m%d')}.md"
        render_weekly_report(
            template_dir=Path("src/reporting/templates"),
            output_path=output_md,
            period_start=start,
            period_end=end,
            changes=changes,
            offers=offers,
            social=social,
            recommendations=recommendations,
        )

        insight = Insight(
            period_start=start,
            period_end=end,
            narrative_md=narrative_md,
            recommendations_json=recommendations,
            evidence_links_json=list({c["url"] for c in changes})[:50],
        )
        session.add(insight)
        session.commit()

    export_table_csv(cfg.export_dir / "changes.csv", changes)
    export_table_csv(cfg.export_dir / "offers_plans.csv", offers)
    export_table_csv(cfg.export_dir / "social_trends.csv", social)

    alerts = [c for c in changes if c["impact_score"] >= 60]
    export_table_csv(cfg.export_dir / "alerts.csv", alerts)
    (cfg.export_dir / "weekly_narrative.json").write_text(json.dumps({"narrative_md": narrative_md, "recommendations": recommendations}, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Bahrain telecom intelligence agent")
    parser.add_argument("command", choices=["crawl", "social-aggregate", "weekly-report"])
    parser.add_argument("--sources", default="sources.yaml")
    args = parser.parse_args()

    if args.command == "crawl":
        run_crawl(Path(args.sources))
    elif args.command == "social-aggregate":
        run_social_aggregate()
    elif args.command == "weekly-report":
        run_weekly_report()


if __name__ == "__main__":
    main()
