import { useCallback, useEffect, useMemo, useState } from "react";
import { apiUrl } from "./api.js";
import { Header } from "./components/Header.jsx";
import { HotRank } from "./components/HotRank.jsx";
import { ArticleGrid } from "./components/ArticleGrid.jsx";
import { LiveTimeline } from "./components/LiveTimeline.jsx";
import { useDebouncedValue } from "./hooks/useDebouncedValue.js";
import { useHotRank } from "./hooks/useHotRank.js";
import { useLiveSocket } from "./hooks/useLiveSocket.js";
import { useNewsFeed } from "./hooks/useNewsFeed.js";
import { useTheme } from "./hooks/useTheme.js";

export default function App() {
  const { dark, toggle: toggleTheme } = useTheme();
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebouncedValue(search, 320);
  const [sourceFilter, setSourceFilter] = useState(null);
  const [realtime, setRealtime] = useState(true);
  const [mobileTab, setMobileTab] = useState("feed");
  const [liveDrawerOpen, setLiveDrawerOpen] = useState(false);
  const [refreshBusy, setRefreshBusy] = useState(false);
  const [highlightUrls, setHighlightUrls] = useState(() => new Set());

  const { items: hotItems, loading: hotLoading, refresh: refreshHot } = useHotRank(20);

  const {
    items: feedItems,
    loading: feedLoading,
    error: feedError,
    page,
    totalPages,
    reload: reloadFeed,
    loadMore,
    prependArticles,
  } = useNewsFeed({
    search: debouncedSearch,
    sourceFilter,
    pageSize: 14,
  });

  const onWsBatch = useCallback(
    (batch) => {
      prependArticles(batch);
      refreshHot();
      const urls = new Set(batch.map((a) => a.url).filter(Boolean));
      setHighlightUrls(urls);
    },
    [prependArticles, refreshHot],
  );

  const { connected, timeline, unread, clearUnread } = useLiveSocket(realtime, onWsBatch);

  useEffect(() => {
    if (!highlightUrls.size) return undefined;
    const t = setTimeout(() => setHighlightUrls(new Set()), 1800);
    return () => clearTimeout(t);
  }, [highlightUrls]);

  const pollTick = useMemo(() => (realtime ? 120_000 : 60_000), [realtime]);

  useEffect(() => {
    const id = setInterval(() => {
      reloadFeed();
      refreshHot();
    }, pollTick);
    return () => clearInterval(id);
  }, [pollTick, reloadFeed, refreshHot]);

  const handleManualRefresh = async () => {
    setRefreshBusy(true);
    try {
      await fetch(apiUrl("/api/refresh"), { method: "POST" });
      await Promise.all([reloadFeed(), refreshHot()]);
    } catch {
      /* ignore */
    } finally {
      setRefreshBusy(false);
    }
  };

  const openLiveMobile = () => {
    setLiveDrawerOpen(true);
    clearUnread();
  };

  const mobileTabs = (
    <div className="btm-nav md:hidden bg-base-100 border-t border-base-300 z-50">
      <button type="button" className={mobileTab === "hot" ? "active text-brand" : ""} onClick={() => setMobileTab("hot")}>
        <span className="text-lg">🔥</span>
        <span className="btm-nav-label">热门</span>
      </button>
      <button type="button" className={mobileTab === "feed" ? "active text-brand" : ""} onClick={() => setMobileTab("feed")}>
        <span className="text-lg">📰</span>
        <span className="btm-nav-label">列表</span>
      </button>
      <button type="button" className={mobileTab === "live" ? "active text-brand" : ""} onClick={() => setMobileTab("live")}>
        <span className="text-lg relative inline-block">
          ⚡
          {unread > 0 && (
            <span className="badge badge-error badge-xs absolute -top-2 -right-3 scale-75">{unread > 99 ? "99+" : unread}</span>
          )}
        </span>
        <span className="btm-nav-label">实时</span>
      </button>
    </div>
  );

  return (
    <div className="min-h-screen bg-base-200 text-base-content pb-16 md:pb-6">
      <Header
        busy={refreshBusy}
        onRefresh={handleManualRefresh}
        dark={dark}
        onToggleTheme={toggleTheme}
        realtime={realtime}
        onToggleRealtime={() => setRealtime((v) => !v)}
        search={search}
        onSearchChange={setSearch}
      />

      <main className="max-w-[1600px] mx-auto px-2 md:px-4 py-4 gap-4 hidden md:grid md:grid-cols-12 md:items-start md:h-[calc(100vh-5.25rem)]">
        <div className="md:col-span-3 h-full min-h-0 hidden md:block">
          <HotRank
            items={hotItems}
            loading={hotLoading}
            highlightUrls={highlightUrls}
            onPickSource={(s) => setSourceFilter(s)}
          />
        </div>
        <div className="md:col-span-6 overflow-y-auto min-h-0 pr-1">
          {feedError && (
            <div className="alert alert-warning mb-3 text-sm">
              <span>列表加载失败：{feedError}</span>
            </div>
          )}
          <ArticleGrid
            items={feedItems}
            loading={feedLoading}
            page={page}
            totalPages={totalPages}
            loadMore={loadMore}
            sourceFilter={sourceFilter}
            onPickSource={(s) => setSourceFilter(s || null)}
          />
        </div>
        <div className="md:col-span-3 h-full min-h-0 hidden md:block">
          <LiveTimeline
            items={timeline}
            connected={connected}
            unread={unread}
            onClearUnread={clearUnread}
            realtimeEnabled={realtime}
          />
        </div>
      </main>

      {/* Mobile single column + bottom nav */}
      <div className="md:hidden px-2 pb-2 space-y-3">
        {mobileTab === "hot" && (
          <HotRank
            items={hotItems}
            loading={hotLoading}
            highlightUrls={highlightUrls}
            onPickSource={(s) => {
              setSourceFilter(s);
              setMobileTab("feed");
            }}
          />
        )}
        {mobileTab === "feed" && (
          <>
            {feedError && (
              <div className="alert alert-warning text-sm">
                <span>{feedError}</span>
              </div>
            )}
            <ArticleGrid
              items={feedItems}
              loading={feedLoading}
              page={page}
              totalPages={totalPages}
              loadMore={loadMore}
              sourceFilter={sourceFilter}
              onPickSource={(s) => setSourceFilter(s || null)}
            />
            <div className="flex justify-end">
              <button type="button" className="btn btn-sm btn-outline gap-2" onClick={openLiveMobile}>
                实时动态
                {unread > 0 && <span className="badge badge-error badge-sm">{unread}</span>}
              </button>
            </div>
          </>
        )}
        {mobileTab === "live" && (
          <LiveTimeline
            items={timeline}
            connected={connected}
            unread={unread}
            onClearUnread={clearUnread}
            realtimeEnabled={realtime}
          />
        )}
      </div>

      {liveDrawerOpen && (
        <div className="md:hidden fixed inset-0 z-50 flex">
          <button
            type="button"
            className="flex-1 bg-black/50 border-0 cursor-default"
            aria-label="关闭抽屉背景"
            onClick={() => setLiveDrawerOpen(false)}
          />
          <div className="w-[min(100vw,380px)] max-w-full h-full bg-base-100 shadow-2xl border-l border-base-300 overflow-y-auto p-3">
            <div className="flex justify-between items-center mb-2">
              <span className="font-semibold">实时推送</span>
              <button type="button" className="btn btn-sm" onClick={() => setLiveDrawerOpen(false)}>
                关闭
              </button>
            </div>
            <LiveTimeline
              items={timeline}
              connected={connected}
              unread={unread}
              onClearUnread={clearUnread}
              realtimeEnabled={realtime}
            />
          </div>
        </div>
      )}

      {mobileTabs}
    </div>
  );
}
