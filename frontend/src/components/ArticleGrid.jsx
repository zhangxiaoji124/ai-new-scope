import { useCallback } from "react";
import { relativeTime } from "../utils/time.js";
import { useNearViewportBottom } from "../hooks/useNearViewportBottom.js";

function heatAccent(score) {
  const s = Number(score ?? 0);
  if (s >= 70) return "border-l-error";
  if (s >= 40) return "border-l-warning";
  return "border-l-base-300";
}

export function ArticleGrid({
  items,
  loading,
  page,
  totalPages,
  loadMore,
  sourceFilter,
  onPickSource,
}) {
  const handleNear = useCallback(() => {
    loadMore();
  }, [loadMore]);

  const sentinelRef = useNearViewportBottom(handleNear, {
    enabled: Boolean(items?.length) && page < totalPages && !loading,
  });

  return (
    <section className="flex flex-col gap-3 min-h-0">
      <div className="flex items-center justify-between gap-2 flex-wrap">
        <div className="flex items-center gap-2">
          <h2 className="text-lg font-semibold">文章列表</h2>
          {sourceFilter && (
            <button type="button" className="btn btn-xs btn-outline" onClick={() => onPickSource(null)}>
              清除来源：{sourceFilter}
            </button>
          )}
        </div>
        {loading && <span className="loading loading-spinner loading-sm" />}
      </div>

      <div className="columns-1 md:columns-2 gap-4 space-y-4">
        {(items || []).map((a) => (
          <article
            key={a.url || a.id}
            className={`break-inside-avoid mb-4 rounded-xl bg-base-100 shadow-md hover:shadow-xl transition-shadow border border-base-300 border-l-4 ${heatAccent(
              a.hot_score,
            )}`}
          >
            <div className="p-4 space-y-2">
              <div className="flex items-center gap-2 flex-wrap">
                <button
                  type="button"
                  className="badge badge-outline badge-sm cursor-pointer"
                  onClick={() => onPickSource(a.source)}
                >
                  {a.source}
                </button>
                <span className="text-xs text-base-content/60">{relativeTime(a.published_at || a.fetched_at)}</span>
              </div>
              <a href={a.url} target="_blank" rel="noreferrer" className="link link-hover font-semibold leading-snug">
                {a.title}
              </a>
              {a.summary ? (
                <p className="text-sm text-base-content/75 leading-relaxed line-clamp-4">{a.summary}</p>
              ) : null}
              <div className="flex flex-wrap gap-1">
                {(a.tags || []).slice(0, 4).map((t) => (
                  <span key={t} className="badge badge-ghost badge-xs">
                    {t}
                  </span>
                ))}
              </div>
            </div>
          </article>
        ))}
      </div>

      <div ref={sentinelRef} className="h-8 w-full" />

      {!loading && (!items || items.length === 0) && (
        <div className="text-center text-base-content/60 py-16">暂无文章，尝试后端抓取或放宽筛选条件。</div>
      )}

      {page >= totalPages && items?.length > 0 && (
        <p className="text-center text-xs text-base-content/50 pb-4">已加载全部</p>
      )}
    </section>
  );
}
