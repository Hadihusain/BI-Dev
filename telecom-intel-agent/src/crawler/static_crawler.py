from __future__ import annotations

import hashlib
import time
import urllib.robotparser
from dataclasses import dataclass

import httpx

from src.config import AppConfig, SourceConfig
from src.crawler.normalize import clean_html_to_text


@dataclass
class CrawlResult:
    url: str
    status_code: int
    raw_html: str
    cleaned_text: str
    cleaned_hash: str


def _allowed_by_robots(base_url: str, user_agent: str, target_url: str) -> bool:
    robots_url = base_url.rstrip("/") + "/robots.txt"
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(robots_url)
    try:
        rp.read()
        return rp.can_fetch(user_agent, target_url)
    except Exception:
        return False


def fetch_static(url: str, source: SourceConfig, cfg: AppConfig) -> CrawlResult | None:
    if source.robots_required and not _allowed_by_robots(str(source.base_url), cfg.user_agent, url):
        return None

    with httpx.Client(timeout=cfg.request_timeout, headers={"User-Agent": cfg.user_agent}, follow_redirects=True) as client:
        resp = client.get(url)
        time.sleep(cfg.crawl_delay_seconds)

    cleaned_text = clean_html_to_text(resp.text)
    cleaned_hash = hashlib.sha256(cleaned_text.encode("utf-8")).hexdigest()
    return CrawlResult(
        url=url,
        status_code=resp.status_code,
        raw_html=resp.text,
        cleaned_text=cleaned_text,
        cleaned_hash=cleaned_hash,
    )
