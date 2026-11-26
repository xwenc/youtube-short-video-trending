from datetime import datetime, date
from sqlalchemy import Column, BigInteger, Integer, String, DateTime, Date, Enum, Numeric, JSON, ForeignKey
from app.database import Base


class CrawlBatch(Base):
    __tablename__ = "crawl_batches"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    region_code = Column(String(10), nullable=False)
    query_keyword = Column(String(100), default="")
    status = Column(String(20), nullable=False, default="completed")
    long_video_count = Column(Integer, nullable=False, default=0)
    short_video_count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class GamingVideo(Base):
    __tablename__ = "gaming_videos"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    batch_id = Column(BigInteger, ForeignKey("crawl_batches.id", ondelete="CASCADE"), nullable=False)
    video_id = Column(String(32), nullable=False)
    video_type = Column(Enum("long", "short"), nullable=False)
    region_code = Column(String(10), nullable=False)
    title = Column(String(500), nullable=False)
    channel_title = Column(String(255), nullable=False)
    channel_id = Column(String(64), nullable=False)
    thumbnail_url = Column(String(500), nullable=False)
    duration_sec = Column(Integer, nullable=False, default=0)
    view_count = Column(BigInteger, nullable=False, default=0)
    like_count = Column(BigInteger, nullable=False, default=0)
    comment_count = Column(BigInteger, nullable=False, default=0)
    views_per_hour = Column(Numeric(14, 2), nullable=False, default=0)
    tags_json = Column(JSON, nullable=True)
    published_at = Column(DateTime, nullable=False)
    snapshot_date = Column(Date, nullable=False, default=date.today)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


class TrendingKeyword(Base):
    __tablename__ = "trending_keywords"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    snapshot_date = Column(Date, nullable=False, default=date.today)
    region_code = Column(String(10), nullable=False)
    keyword = Column(String(120), nullable=False)
    source_type = Column(Enum("video_tag", "title_ngram", "autocomplete"), nullable=False)
    video_mentions = Column(Integer, nullable=False, default=1)
    total_views = Column(BigInteger, nullable=False, default=0)
    heat_score = Column(Numeric(14, 2), nullable=False, default=0)
    rank_delta = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
