from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, HttpUrl


class SourceConfig(BaseModel):
    name: str
    base_url: HttpUrl
    seed_urls: list[HttpUrl]
    type: Literal["static", "dynamic"]
    robots_required: bool = True
    crawl_depth: int = Field(default=1, ge=1, le=3)
    include_patterns: list[str] = Field(default_factory=list)
    exclude_patterns: list[str] = Field(default_factory=list)
    frequency: Literal["daily", "weekly"] = "daily"
    priority: Literal["high", "medium", "low"] = "medium"


class AppConfig(BaseModel):
    db_url: str = "sqlite:///data/telecom_intel.db"
    user_agent: str = "BahrainTelecomIntelBot/1.0"
    request_timeout: int = 20
    crawl_delay_seconds: int = 2
    snapshot_dir: Path = Path("data/snapshots")
    export_dir: Path = Path("data/exports")


class SourcesFile(BaseModel):
    sources: list[SourceConfig]


def load_env_config() -> AppConfig:
    return AppConfig(
        db_url=os.getenv("DB_URL", "sqlite:///data/telecom_intel.db"),
        user_agent=os.getenv("USER_AGENT", "BahrainTelecomIntelBot/1.0"),
        request_timeout=int(os.getenv("REQUEST_TIMEOUT", "20")),
        crawl_delay_seconds=int(os.getenv("CRAWL_DELAY_SECONDS", "2")),
        snapshot_dir=Path(os.getenv("SNAPSHOT_DIR", "data/snapshots")),
        export_dir=Path(os.getenv("EXPORT_DIR", "data/exports")),
    )


def load_sources(path: Path) -> list[SourceConfig]:
    payload = yaml.safe_load(path.read_text())
    return SourcesFile.model_validate(payload).sources
