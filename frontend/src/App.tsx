import React, { useEffect, useState } from "react";
import { Flame, RefreshCw, PlaySquare, Smartphone, Hash, TrendingUp, ExternalLink } from "lucide-react";
import { fetchKeywords, fetchVideos, GamingVideo, syncRadarData, TrendingKeyword } from "./api";

const REGIONS = [
  { code: "US", label: "美国 (US)" },
  { code: "ES", label: "西班牙 (ES)" },
  { code: "JP", label: "日本 (JP)" },
  { code: "TW", label: "中国台湾 (TW)" },
  { code: "GB", label: "英国 (GB)" },
];

export default function App() {
  const [region, setRegion] = useState("US");
  const [activeTab, setActiveTab] = useState<"short" | "long" | "keywords">("short");
  const [sortBy, setSortBy] = useState<"view_count" | "views_per_hour">("view_count");
  const [seedInput, setSeedInput] = useState("Minecraft, GTA 6, Roblox, Valorant, Fortnite");

  const [shorts, setShorts] = useState<GamingVideo[]>([]);
  const [longs, setLongs] = useState<GamingVideo[]>([]);
  const [keywords, setKeywords] = useState<TrendingKeyword[]>([]);
  const [loading, setLoading] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  const loadAll = async () => {
    setLoading(true);
    setErrorMsg("");
    try {
      const [sData, lData, kData] = await Promise.all([
        fetchVideos("short", region, sortBy),
        fetchVideos("long", region, sortBy),
        fetchKeywords(region),
      ]);
      setShorts(sData);
      setLongs(lData);
      setKeywords(kData);
    } catch (e: any) {
      setErrorMsg(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, [region, sortBy]);

  const handleSync = async () => {
    setSyncing(true);
    setErrorMsg("");
    try {
      const seeds = seedInput
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      await syncRadarData(region, seeds);
      await loadAll();
    } catch (e: any) {
      setErrorMsg(e.message);
    } finally {
      setSyncing(false);
    }
  };

  const formatNum = (n: number) => {
    if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
    if (n >= 1_000) return `${(n / 1_000).toFixed(1)}K`;
    return String(n);
  };

  const currentVideos = activeTab === "short" ? shorts : longs;

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <header className="border-b border-slate-800 bg-slate-900/80 sticky top-0 z-10 backdrop-blur">
        <div className="max-w-7xl mx-auto px-4 py-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2.5">
            <Flame className="w-7 h-7 text-rose-500" />
            <div>
              <h1 className="text-lg font-bold tracking-tight">YouTube 游戏热点 & Shorts 雷达</h1>
              <p className="text-xs text-slate-400">每日爆款游戏短视频 · 官方趋势榜 · 实时飙升热度词</p>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <select
              value={region}
              onChange={(e) => setRegion(e.target.value)}
              className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm"
            >
              {REGIONS.map((r) => (
                <option key={r.code} value={r.code}>
                  {r.label}
                </option>
              ))}
            </select>

            <input
              type="text"
              value={seedInput}
              onChange={(e) => setSeedInput(e.target.value)}
              placeholder="监控核心词（逗号分隔）"
              className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm w-72"
            />

            <button
              onClick={handleSync}
              disabled={syncing}
              className="flex items-center gap-2 bg-rose-600 hover:bg-rose-500 disabled:opacity-50 px-4 py-2 rounded-lg text-sm font-medium transition"
            >
              <RefreshCw className={`w-4 h-4 ${syncing ? "animate-spin" : ""}`} />
              {syncing ? "正在采集..." : "立即采集今日数据"}
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6">
        {errorMsg && (
          <div className="mb-4 p-3 rounded-lg bg-red-950/70 border border-red-700 text-red-200 text-sm">
            {errorMsg}
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
          <div className="flex bg-slate-900 p-1 rounded-xl border border-slate-800">
            <button
              onClick={() => setActiveTab("short")}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition ${
                activeTab === "short" ? "bg-rose-600 text-white" : "text-slate-400 hover:text-white"
              }`}
            >
              <Smartphone className="w-4 h-4" />
              热门游戏 Shorts ({shorts.length})
            </button>
            <button
              onClick={() => setActiveTab("long")}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition ${
                activeTab === "long" ? "bg-rose-600 text-white" : "text-slate-400 hover:text-white"
              }`}
            >
              <PlaySquare className="w-4 h-4" />
              每日趋势长视频 ({longs.length})
            </button>
            <button
              onClick={() => setActiveTab("keywords")}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition ${
                activeTab === "keywords" ? "bg-rose-600 text-white" : "text-slate-400 hover:text-white"
              }`}
            >
              <Hash className="w-4 h-4" />
              今日游戏热度词 ({keywords.length})
            </button>
          </div>

          {activeTab !== "keywords" && (
            <div className="flex items-center gap-2 text-sm">
              <span className="text-slate-400">排序方式：</span>
              <button
                onClick={() => setSortBy("view_count")}
                className={`px-3 py-1.5 rounded-lg border ${
                  sortBy === "view_count"
                    ? "border-rose-500 bg-rose-500/10 text-rose-300"
                    : "border-slate-700 text-slate-400"
                }`}
              >
                总播放量
              </button>
              <button
                onClick={() => setSortBy("views_per_hour")}
                className={`px-3 py-1.5 rounded-lg border ${
                  sortBy === "views_per_hour"
                    ? "border-rose-500 bg-rose-500/10 text-rose-300"
                    : "border-slate-700 text-slate-400"
                }`}
              >
                小时爆发增速
              </button>
            </div>
          )}
        </div>

        {loading ? (
          <div className="text-center py-20 text-slate-400">正在加载本地 MySQL 归档数据...</div>
        ) : activeTab === "keywords" ? (
          <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 text-xs uppercase bg-slate-900/50">
                  <th className="py-3.5 px-4">排名</th>
                  <th className="py-3.5 px-4">热度词 / 话题词</th>
                  <th className="py-3.5 px-4">来源维度</th>
                  <th className="py-3.5 px-4">高热视频命中数</th>
                  <th className="py-3.5 px-4">关联视频总播放</th>
                  <th className="py-3.5 px-4">综合热度分</th>
                  <th className="py-3.5 px-4">趋势变化</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70 text-sm">
                {keywords.map((kw, index) => (
                  <tr key={kw.id} className="hover:bg-slate-800/40">
                    <td className="py-3 px-4 font-mono text-slate-400">#{index + 1}</td>
                    <td className="py-3 px-4 font-semibold text-white">{kw.keyword}</td>
                    <td className="py-3 px-4">
                      <span className="px-2 py-0.5 rounded text-xs bg-slate-800 text-slate-300 border border-slate-700">
                        {kw.source_type === "video_tag"
                          ? "爆款标签"
                          : kw.source_type === "autocomplete"
                          ? "搜索实时联想"
                          : "标题高频词组"}
                      </span>
                    </td>
                    <td className="py-3 px-4">{kw.video_mentions} 条</td>
                    <td className="py-3 px-4 text-emerald-400 font-medium">{formatNum(kw.total_views)}</td>
                    <td className="py-3 px-4 font-bold text-rose-400">{kw.heat_score}</td>
                    <td className="py-3 px-4">
                      {kw.rank_delta === 99 ? (
                        <span className="text-xs px-2 py-0.5 rounded bg-amber-500/20 text-amber-300">NEW 新上榜</span>
                      ) : kw.rank_delta > 0 ? (
                        <span className="text-emerald-400 flex items-center gap-1">
                          <TrendingUp className="w-3.5 h-3.5" /> +{kw.rank_delta}
                        </span>
                      ) : kw.rank_delta < 0 ? (
                        <span className="text-slate-500">{kw.rank_delta}</span>
                      ) : (
                        <span className="text-slate-500">-</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {keywords.length === 0 && (
              <div className="p-10 text-center text-slate-500">今日暂无数据，请点击右上角「立即采集今日数据」</div>
            )}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
            {currentVideos.map((v) => {
              const url =
                v.video_type === "short"
                  ? `https://www.youtube.com/shorts/${v.video_id}`
                  : `https://www.youtube.com/watch?v=${v.video_id}`;
              return (
                <div
                  key={v.id}
                  className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden flex flex-col hover:border-slate-700 transition"
                >
                  <div className="relative aspect-video bg-slate-800">
                    <img src={v.thumbnail_url} alt={v.title} className="w-full h-full object-cover" />
                    <span className="absolute bottom-2 right-2 bg-black/80 text-xs px-2 py-0.5 rounded font-mono">
                      {v.duration_sec}s
                    </span>
                  </div>
                  <div className="p-4 flex-1 flex flex-col justify-between">
                    <div>
                      <a
                        href={url}
                        target="_blank"
                        rel="noreferrer"
                        className="font-semibold text-sm line-clamp-2 hover:text-rose-400 transition flex items-start gap-1"
                      >
                        <span>{v.title}</span>
                        <ExternalLink className="w-3.5 h-3.5 shrink-0 mt-0.5 text-slate-500" />
                      </a>
                      <p className="text-xs text-slate-400 mt-1.5">{v.channel_title}</p>
                    </div>

                    <div className="mt-4 pt-3 border-t border-slate-800 flex items-center justify-between text-xs">
                      <span className="text-emerald-400 font-semibold">{formatNum(v.view_count)} 播放</span>
                      <span className="text-amber-400">{formatNum(v.views_per_hour)}/小时</span>
                      <span className="text-slate-400">👍 {formatNum(v.like_count)}</span>
                    </div>
                  </div>
                </div>
              );
            })}
            {currentVideos.length === 0 && (
              <div className="col-span-full py-16 text-center text-slate-500">
                当前日期与地区暂无视频快照，请点击右上角「立即采集今日数据」。
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
