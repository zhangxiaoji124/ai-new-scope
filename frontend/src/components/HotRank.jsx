import { useEffect, useRef } from "react";
import { relativeTime } from "../utils/time.js";

function sourceEmoji(name) {
  const n = (name || "").toLowerCase();
  if (n.includes("hack")) return "🟠";
  if (n.includes("openai")) return "🤖";
  if (n.includes("google")) return "🔵";
  if (n.includes("meta")) return "∞";
  if (n.includes("机器") || n.includes("量子")) return "🇨🇳";
  return "📰";
}

export function HotRank({ items, loading, highlightUrls, onPickSource }) {
  const refs = useRef(new Map());

  useEffect(() => {
    if (!highlightUrls?.size) return;
    for (const url of highlightUrls) {
      const el = refs.current.get(url);
      if (el) {
        el.scrollIntoView({ block: "nearest", behavior: "smooth" });
        break;
      }
    }
  }, [highlightUrls, items]);

  return (
    <aside className="card bg-base-100 shadow-lg border border-base-300 h-full flex flex-col min-h-0">
      <div className="card-body p-4 gap-3 min-h-0 flex flex-col">
        <div className="flex items-center justify-between gap-2">
          <h2 className="card-title text-base">热门排行</h2>
          {loading && <span className="loading loading-spinner loading-xs" />}
        </div>

        <div className="overflow-y-auto flex-1 space-y-2 pr-1">
          {(items || []).map((a, idx) => {
            const hot = Number(a.hot_score ?? 0);
            const width = Math.max(4, Math.min(100, hot));
            const flash = highlightUrls?.has(a.url);

            return (
              <div
                key={a.url || a.id}
                ref={(el) => {
                  if (el && a.url) refs.current.set(a.url, el);
                }}
                className={`rounded-xl border border-base-300 bg-base-200/40 hover:bg-base-200 transition-shadow hover:shadow-md px-3 py-2 ${
                  flash ? "hot-flash" : ""
                }`}
              >
                <div className="flex items-start gap-2">
                  <span className="text-xs font-mono text-base-content/50 w-5 shrink-0 pt-0.5">
                    {idx + 1}
                  </span>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs">{sourceEmoji(a.source)}</span>
                      <button
                        type="button"
                        className="badge badge-sm badge-outline max-w-[8rem] truncate text-[10px]"
                        title={`筛选来源：${a.source}`}
                        onClick={() => onPickSource?.(a.source)}
                      >
                        {a.source}
                      </button>
                    </div>
                    <a
                      href={a.url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-sm font-medium leading-snug line-clamp-2 text-base-content link link-hover block"
                    >
                      {a.title}
                    </a>
                    <div className="mt-2">
                      <div className="flex justify-between text-[10px] text-base-content/60 mb-0.5">
                        <span>热度</span>
                        <span>{hot.toFixed(1)}</span>
                      </div>
                      <div className="h-2 rounded-full bg-base-300 overflow-hidden">
                        <div
                          className="h-full rounded-full bg-gradient-to-r from-brand via-fuchsia-500 to-rose-500 transition-all"
                          style={{ width: `${width}%` }}
                        />
                      </div>
                    </div>
                    <div className="text-[10px] text-base-content/50 mt-1">
                      {relativeTime(a.published_at || a.fetched_at)}
                    </div>
                  </div>
                </div>
              </div>
            );
          })}

          {!loading && (!items || items.length === 0) && (
            <div className="text-sm text-base-content/60 py-8 text-center">
              暂无数据，稍后自动抓取或点击顶部「刷新」。
            </div>
          )}
        </div>
      </div>
    </aside>
  );
}
