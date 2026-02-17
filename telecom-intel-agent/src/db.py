from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Page(Base):
    __tablename__ = "pages"
    page_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_name: Mapped[str] = mapped_column(String(100), index=True)
    url: Mapped[str] = mapped_column(Text, unique=True)
    type: Mapped[str] = mapped_column(String(20))
    last_crawled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    snapshots: Mapped[list[Snapshot]] = relationship(back_populates="page")


class Snapshot(Base):
    __tablename__ = "snapshots"
    snapshot_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    page_id: Mapped[int] = mapped_column(ForeignKey("pages.page_id"), index=True)
    crawled_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    raw_html_path: Mapped[str] = mapped_column(Text)
    cleaned_text_path: Mapped[str] = mapped_column(Text)
    cleaned_text_hash: Mapped[str] = mapped_column(String(64), index=True)
    page: Mapped[Page] = relationship(back_populates="snapshots")


class Change(Base):
    __tablename__ = "changes"
    change_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    page_id: Mapped[int] = mapped_column(ForeignKey("pages.page_id"), index=True)
    detected_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    before_snapshot_id: Mapped[int] = mapped_column(Integer)
    after_snapshot_id: Mapped[int] = mapped_column(Integer)
    diff_json: Mapped[dict] = mapped_column(JSON)
    change_summary: Mapped[str] = mapped_column(Text)
    change_type: Mapped[str] = mapped_column(String(50))
    impact_score: Mapped[float] = mapped_column(Float)


class OfferPlan(Base):
    __tablename__ = "offers_plans"
    item_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_name: Mapped[str] = mapped_column(String(100), index=True)
    url: Mapped[str] = mapped_column(Text)
    extracted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    category: Mapped[str] = mapped_column(String(50))
    plan_name: Mapped[str] = mapped_column(String(255))
    price: Mapped[float | None] = mapped_column(Float, nullable=True)
    currency: Mapped[str | None] = mapped_column(String(10), nullable=True)
    duration: Mapped[str | None] = mapped_column(String(100), nullable=True)
    features_json: Mapped[dict] = mapped_column(JSON)
    terms_json: Mapped[dict] = mapped_column(JSON)


class SocialPostAgg(Base):
    __tablename__ = "social_posts_agg"
    agg_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    platform: Mapped[str] = mapped_column(String(50))
    brand: Mapped[str] = mapped_column(String(50), index=True)
    date: Mapped[datetime] = mapped_column(Date)
    mentions_count: Mapped[int] = mapped_column(Integer)
    top_hashtags: Mapped[list] = mapped_column(JSON)
    top_topics: Mapped[list] = mapped_column(JSON)
    sentiment_score: Mapped[float] = mapped_column(Float)
    examples_urls: Mapped[list] = mapped_column(JSON)


class Insight(Base):
    __tablename__ = "insights"
    insight_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    period_start: Mapped[datetime] = mapped_column(DateTime)
    period_end: Mapped[datetime] = mapped_column(DateTime)
    narrative_md: Mapped[str] = mapped_column(Text)
    recommendations_json: Mapped[list] = mapped_column(JSON)
    evidence_links_json: Mapped[list] = mapped_column(JSON)


def init_db(db_url: str):
    engine = create_engine(db_url, future=True)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, future=True)
