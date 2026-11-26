import re
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
import httpx
from app.config import settings

YT_API_BASE = "https://www.googleapis.com/youtube/v3"
YT_SUGGEST_URL = "https://suggestqueries.google.com/complete/search"


def parse_iso8601_duration(duration_str: str) -> int:
    match = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", duration_str or "")
    if not match:
        return 0
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    return hours * 3600 + minutes * 60 + seconds


def normalize_video_item(item: Dict[str, Any], region_code: str, forced_type: str = None) -> Dict[str, Any]:
    snippet = item.get("snippet", {})
    stats = item.get("statistics", {})
    content = item.get("contentDetails", {})

    duration_sec = parse_iso8601_duration(content.get("duration", ""))
    title = snippet.get("title", "")
    tags = snippet.get("tags", []) or []

    is_short = (
        duration_sec > 0 and duration_sec <= 60
        or "#shorts" in title.lower()
        or any(t.lower() == "shorts" for t in tags)
    )
    video_type = forced_type or ("short" if is_short else "long")

    published_raw = snippet.get("publishedAt", "")
    published_dt = datetime.fromisoformat(published_raw.replace("Z", "+00:00")).replace(tzinfo=None)

    hours_elapsed = max((datetime.utcnow() - published_dt).total_seconds() / 3600.0, 1.0)
    view_count = int(stats.get("viewCount", 0))
    views_per_hour = round(view_count / hours_elapsed, 2)

    thumbs = snippet.get("thumbnails", {})
    thumb_url = (
        thumbs.get("high", {}).get("url")
        or thumbs.get("medium", {}).get("url")
        or thumbs.get("default", {}).get("url")
        or ""
    )

    return {
        "video_id": item["id"],
        "video_type": video_type,
        "region_code": region_code,
        "title": title[:500],
        "channel_title": snippet.get("channelTitle", "")[:255],
        "channel_id": snippet.get("channelId", ""),
        "thumbnail_url": thumb_url,
        "duration_sec": duration_sec,
        "view_count": view_count,
        "like_count": int(stats.get("likeCount", 0)),
        "comment_count": int(stats.get("commentCount", 0)),
        "views_per_hour": views_per_hour,
        "tags_json": tags[:25],
        "published_at": published_dt,
    }


async def fetch_trending_gaming_long_videos(region_code: str = "US", max_results: int = 30) -> List[Dict[str, Any]]:
    if not settings.youtube_api_key:
        raise ValueError("缺少 YOUTUBE_API_KEY，请在 backend/.env 中配置")

    params = {
        "part": "snippet,statistics,contentDetails",
        "chart": "mostPopular",
        "videoCategoryId": "20",
        "regionCode": region_code,
        "maxResults": max_results,
        "key": settings.youtube_api_key,
    }
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.get(f"{YT_API_BASE}/videos", params=params)
        resp.raise_for_status()
        data = resp.json()

    results = []
    for item in data.get("items", []):
        normalized = normalize_video_item(item, region_code)
        if normalized["video_type"] == "long":
            results.append(normalized)
    return results


async def fetch_hot_gaming_shorts(
    region_code: str = "US",
    seed_keywords: List[str] = None,
    hours_back: int = 48,
) -> List[Dict[str, Any]]:
    if not settings.youtube_api_key:
        raise ValueError("缺少 YOUTUBE_API_KEY，请在 backend/.env 中配置")

    published_after = (datetime.now(timezone.utc) - timedelta(hours=hours_back)).strftime("%Y-%m-%dT%H:%M:%SZ")
    queries = ["gaming #shorts"]
    if seed_keywords:
        queries.extend([f"{kw} #shorts" for kw in seed_keywords[:3]])

    candidate_ids = set()
    async with httpx.AsyncClient(timeout=20.0) as client:
        for q in queries:
            search_params = {
                "part": "id",
                "type": "video",
                "videoCategoryId": "20",
                "videoDuration": "short",
                "order": "viewCount",
                "regionCode": region_code,
                "publishedAfter": published_after,
                "q": q,
                "maxResults": 20,
                "key": settings.youtube_api_key,
            }
            s_resp = await client.get(f"{YT_API_BASE}/search", params=search_params)
            s_resp.raise_for_status()
            for item in s_resp.json().get("items", []):
                vid = item.get("id", {}).get("videoId")
                if vid:
                    candidate_ids.add(vid)

        if not candidate_ids:
            return []

        id_list = list(candidate_ids)[:50]
        detail_params = {
            "part": "snippet,statistics,contentDetails",
            "id": ",".join(id_list),
            "key": settings.youtube_api_key,
        }
        v_resp = await client.get(f"{YT_API_BASE}/videos", params=detail_params)
        v_resp.raise_for_status()
        items = v_resp.json().get("items", [])

    shorts = []
    for item in items:
        normalized = normalize_video_item(item, region_code)
        if normalized["duration_sec"] <= 65:
            normalized["video_type"] = "short"
            shorts.append(normalized)

    shorts.sort(key=lambda x: x["view_count"], reverse=True)
    return shorts[:30]


async def fetch_youtube_autocomplete_keywords(seed_keywords: List[str], region_code: str = "US") -> List[str]:
    suggestions = set()
    async with httpx.AsyncClient(timeout=10.0) as client:
        for seed in seed_keywords[:6]:
            params = {
                "client": "firefox",
                "ds": "yt",
                "gl": region_code.lower(),
                "q": f"{seed} ",
            }
            try:
                resp = await client.get(YT_SUGGEST_URL, params=params)
                if resp.status_code == 200:
                    payload = resp.json()
                    if isinstance(payload, list) and len(payload) > 1:
                        for kw in payload[1][:8]:
                            clean_kw = kw.strip().lower()
                            if len(clean_kw) >= 3:
                                suggestions.add(clean_kw)
            except Exception:
                continue
    return list(suggestions)
