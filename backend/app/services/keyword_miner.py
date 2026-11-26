import re
import math
from collections import defaultdict
from typing import List, Dict, Any

STOP_WORDS = {
    "the", "and", "for", "with", "this", "that", "from", "you", "your", "new",
    "video", "shorts", "short", "gaming", "game", "games", "gameplay", "part",
    "ep", "episode", "live", "official", "full", "how", "what", "why", "can",
    "not", "all", "best", "top", "2025", "2026", "vs", "in", "on", "at", "to", "of", "a", "is"
}


def extract_trending_keywords(
    videos: List[Dict[str, Any]],
    autocomplete_words: List[str],
) -> List[Dict[str, Any]]:
    kw_stats = defaultdict(lambda: {
        "source_type": "video_tag",
        "video_mentions": 0,
        "total_views": 0,
        "views_per_hour_sum": 0.0,
    })

    for v in videos:
        views = int(v.get("view_count", 0))
        vph = float(v.get("views_per_hour", 0))
        seen_in_video = set()

        for tag in (v.get("tags_json") or []):
            clean_tag = tag.strip().lower()
            if 2 <= len(clean_tag) <= 40 and clean_tag not in STOP_WORDS and clean_tag not in seen_in_video:
                seen_in_video.add(clean_tag)
                kw_stats[clean_tag]["source_type"] = "video_tag"
                kw_stats[clean_tag]["video_mentions"] += 1
                kw_stats[clean_tag]["total_views"] += views
                kw_stats[clean_tag]["views_per_hour_sum"] += vph

        tokens = re.findall(r"[a-zA-Z0-9\u4e00-\u9fa5]{2,}", v.get("title", "").lower())
        filtered_tokens = [t for t in tokens if t not in STOP_WORDS]
        for i in range(len(filtered_tokens) - 1):
            bigram = f"{filtered_tokens[i]} {filtered_tokens[i+1]}"
            if len(bigram) <= 40 and bigram not in seen_in_video:
                seen_in_video.add(bigram)
                if bigram not in kw_stats:
                    kw_stats[bigram]["source_type"] = "title_ngram"
                kw_stats[bigram]["video_mentions"] += 1
                kw_stats[bigram]["total_views"] += views
                kw_stats[bigram]["views_per_hour_sum"] += vph

    for ac_kw in autocomplete_words:
        if ac_kw not in kw_stats:
            kw_stats[ac_kw]["source_type"] = "autocomplete"
            kw_stats[ac_kw]["video_mentions"] = 1
            kw_stats[ac_kw]["total_views"] = 50000
            kw_stats[ac_kw]["views_per_hour_sum"] = 2500.0
        else:
            kw_stats[ac_kw]["video_mentions"] += 2

    ranked_list = []
    for kw, data in kw_stats.items():
        score = (
            data["video_mentions"] * 25.0
            + math.log10(max(data["total_views"], 10)) * 18.0
            + math.log10(max(data["views_per_hour_sum"], 10)) * 22.0
        )
        ranked_list.append({
            "keyword": kw,
            "source_type": data["source_type"],
            "video_mentions": data["video_mentions"],
            "total_views": data["total_views"],
            "heat_score": round(score, 2),
        })

    ranked_list.sort(key=lambda x: x["heat_score"], reverse=True)
    return ranked_list[:40]
