from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel


class SyncRequest(BaseModel):
    region_code: str = "US"
    seed_keywords: List[str] = ["Minecraft", "GTA 6", "Roblox", "Valorant", "Fortnite"]


class VideoOut(BaseModel):
    id: int
    video_id: str
    video_type: str
    region_code: str
    title: str
    channel_title: str
    thumbnail_url: str
    duration_sec: int
    view_count: int
    like_count: int
    comment_count: int
    views_per_hour: float
    tags_json: Optional[List[str]] = []
    published_at: datetime
    snapshot_date: date

    class Config:
        from_attributes = True


class KeywordOut(BaseModel):
    id: int
    keyword: str
    source_type: str
    video_mentions: int
    total_views: int
    heat_score: float
    rank_delta: int
    snapshot_date: date

    class Config:
        from_attributes = True


class SyncResponse(BaseModel):
    batch_id: int
    region_code: str
    long_video_count: int
    short_video_count: int
    keyword_count: int
