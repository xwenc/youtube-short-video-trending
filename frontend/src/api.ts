const API_BASE = "/api/radar";

export interface GamingVideo {
  id: number;
  video_id: string;
  video_type: "long" | "short";
  region_code: string;
  title: string;
  channel_title: string;
  thumbnail_url: string;
  duration_sec: number;
  view_count: number;
  like_count: number;
  comment_count: number;
  views_per_hour: number;
  tags_json: string[];
  published_at: string;
  snapshot_date: string;
}

export interface TrendingKeyword {
  id: number;
  keyword: string;
  source_type: "video_tag" | "title_ngram" | "autocomplete";
  video_mentions: number;
  total_views: number;
  heat_score: number;
  rank_delta: number;
  snapshot_date: string;
}

export async function syncRadarData(regionCode: string, seedKeywords: string[]) {
  const res = await fetch(`${API_BASE}/sync`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ region_code: regionCode, seed_keywords: seedKeywords }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "同步失败");
  }
  return res.json();
}

export async function fetchVideos(
  videoType: "long" | "short",
  regionCode: string,
  sortBy: "view_count" | "views_per_hour" = "view_count"
): Promise<GamingVideo[]> {
  const params = new URLSearchParams({
    video_type: videoType,
    region_code: regionCode,
    sort_by: sortBy,
  });
  const res = await fetch(`${API_BASE}/videos?${params.toString()}`);
  if (!res.ok) throw new Error("获取视频列表失败");
  return res.json();
}

export async function fetchKeywords(regionCode: string): Promise<TrendingKeyword[]> {
  const params = new URLSearchParams({ region_code: regionCode });
  const res = await fetch(`${API_BASE}/keywords?${params.toString()}`);
  if (!res.ok) throw new Error("获取热度词失败");
  return res.json();
}
