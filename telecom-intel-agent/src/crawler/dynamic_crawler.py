from __future__ import annotations

import hashlib
import time

from playwright.sync_api import sync_playwright

from src.config import AppConfig
from src.crawler.normalize import clean_html_to_text
from src.crawler.static_crawler import CrawlResult


def fetch_dynamic(url: str, cfg: AppConfig, wait_selector: str = "body") -> CrawlResult:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(user_agent=cfg.user_agent)
        page.goto(url, wait_until="networkidle", timeout=cfg.request_timeout * 1000)
        page.wait_for_selector(wait_selector, timeout=10_000)
        html = page.content()
        status = 200
        browser.close()

    time.sleep(cfg.crawl_delay_seconds)
    cleaned_text = clean_html_to_text(html)
    cleaned_hash = hashlib.sha256(cleaned_text.encode("utf-8")).hexdigest()
    return CrawlResult(url=url, status_code=status, raw_html=html, cleaned_text=cleaned_text, cleaned_hash=cleaned_hash)
