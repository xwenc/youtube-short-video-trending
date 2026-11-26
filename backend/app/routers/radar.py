from datetime import date, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.dialects.mysql import insert as mysql_insert

from app.database import get_db
from app.models import CrawlBatch, GamingVideo, TrendingKeyword
from app.schemas import SyncRequest, SyncResponse, VideoOut, KeywordOut
from app.services.youtube_client import (
    fetch_trending_gaming_long_videos,
    fetch_hot_gaming_shorts,
    fetch_youtube_autocomplete_keywords,
)
from app.services.keyword_miner import extract_trending_keywords

router = APIRouter(prefix="/api/radar", tags=["YouTube Gaming Radar"])


@router.post("/sync", response_model=SyncResponse)
async def sync_daily_gaming_trends(req: SyncRequest, db: Session = Depends(get_db)):
    region = req.region_code.upper()
    today = date.today()

    try:
        long_videos = await fetch_trending_gaming_long_videos(region_code=region, max_results=25)
        short_videos = await fetch_hot_gaming_shorts(region_code=region, seed_keywords=req.seed_keywords)
        autocomplete_kws = await fetch_youtube_autocomplete_keywords(req.seed_keywords, region_code=region)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"YouTube API 请求失败: {str(exc)}")

    batch = CrawlBatch(
        region_code=region,
        query_keyword=",".join(req.seed_keywords),
        status="completed",
        long_video_count=len(long_videos),
        short_video_count=len(short_videos),
    )
    db.add(batch)
    db.flush()

    all_videos = long_videos + short_videos
    for v in all_videos:
        stmt = mysql_insert(GamingVideo).values(
            batch_id=batch.id,
            snapshot_date=today,
            **v,
        )
        stmt = stmt.on_duplicate_key_update(
            batch_id=batch.id,
            view_count=stmt.inserted.view_count,
            like_count=stmt.inserted.like_count,
            comment_count=stmt.inserted.comment_count,
            views_per_hour=stmt.inserted.views_per_hour,
            tags_json=stmt.inserted.tags_json,
        )
        db.execute(stmt)

    yesterday = today - timedelta(days=1)
    prev_rows = (
        db.query(TrendingKeyword)
        .filter(TrendingKeyword.snapshot_date == yesterday, TrendingKeyword.region_code == region)
        .order_by(TrendingKeyword.heat_score.desc())
        .all()
    )
    prev_rank_map = {row.keyword: idx + 1 for idx, row in enumerate(prev_rows)}

    keywords_data = extract_trending_keywords(all_videos, autocomplete_kws)
    for idx, kw_item in enumerate(keywords_data):
        current_rank = idx + 1
        old_rank = prev_rank_map.get(kw_item["keyword"])
        rank_delta = (old_rank - current_rank) if old_rank else 99

        kw_stmt = mysql_insert(TrendingKeyword).values(
            snapshot_date=today,
            region_code=region,
            keyword=kw_item["keyword"],
            source_type=kw_item["source_type"],
            video_mentions=kw_item["video_mentions"],
            total_views=kw_item["total_views"],
            heat_score=kw_item["heat_score"],
            rank_delta=rank_delta,
        )
        kw_stmt = kw_stmt.on_duplicate_key_update(
            video_mentions=kw_stmt.inserted.video_mentions,
            total_views=kw_stmt.inserted.total_views,
            heat_score=kw_stmt.inserted.heat_score,
            rank_delta=kw_stmt.inserted.rank_delta,
        )
        db.execute(kw_stmt)

    db.commit()
    return SyncResponse(
        batch_id=batch.id,
        region_code=region,
        long_video_count=len(long_videos),
        short_video_count=len(short_videos),
        keyword_count=len(keywords_data),
    )


@router.get("/videos", response_model=List[VideoOut])
def list_videos(
    video_type: str = Query("short", enum=["long", "short"]),
    region_code: str = Query("US"),
    snapshot_date: Optional[date] = None,
    sort_by: str = Query("view_count", enum=["view_count", "views_per_hour"]),
    db: Session = Depends(get_db),
):
    target_date = snapshot_date or date.today()
    order_col = GamingVideo.views_per_hour.desc() if sort_by == "views_per_hour" else GamingVideo.view_count.desc()
    rows = (
        db.query(GamingVideo)
        .filter(
            GamingVideo.region_code == region_code.upper(),
            GamingVideo.video_type == video_type,
            GamingVideo.snapshot_date == target_date,
        )
        .order_by(order_col)
        .limit(40)
        .all()
    )
    return rows


@router.get("/keywords", response_model=List[KeywordOut])
def list_keywords(
    region_code: str = Query("US"),
    snapshot_date: Optional[date] = None,
    db: Session = Depends(get_db),
):
    target_date = snapshot_date or date.today()
    rows = (
        db.query(TrendingKeyword)
        .filter(
            TrendingKeyword.region_code == region_code.upper(),
            TrendingKeyword.snapshot_date == target_date,
        )
        .order_by(TrendingKeyword.heat_score.desc())
        .limit(40)
        .all()
    )
    return rows
