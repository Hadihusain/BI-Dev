# Bahrain Telecom Market Intelligence Agent (Web + Social)

Automated, evidence-first market intelligence pipeline for Bahrain telecom monitoring (Batelco, stc Bahrain, Zain Bahrain).

## What it does
- Crawls configured telecom web pages (static + optional dynamic Playwright pages).
- Stores snapshots and detects meaningful content changes.
- Extracts offers/plans (name, price, duration, features, terms).
- Aggregates public social trend metrics (stubbed for API integrations).
- Scores change impact (deterministic explainable baseline).
- Builds weekly markdown report with evidence links.
- Exports dashboard-ready CSV datasets.

## Legal and compliance guardrails
- Respects `robots.txt` checks for all configured domains.
- Uses polite crawling delays and configurable user-agent.
- Does **not** bypass auth, CAPTCHA, paywalls, or rate limits.
- Supports only public social data aggregation.
- Every insight ties to URL + timestamp + snapshot/diff evidence.

## Quickstart
```bash
cd telecom-intel-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m src.main crawl
python -m src.main weekly-report
```

## CLI commands
- `crawl`: run one crawl pass for all configured sources.
- `social-aggregate`: generate daily social aggregate rows.
- `weekly-report`: create weekly report markdown and CSV exports.

## Project layout
Matches the requested structure from the build specification.

## Notes
- LLM modules are implemented with deterministic fallback templates to keep the project runnable out-of-the-box.
- To enable real LLM completions, set `OPENAI_API_KEY` and integrate your preferred SDK in `src/analysis/llm_*.py`.
