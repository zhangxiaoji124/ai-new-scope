import { relativeTime } from "../utils/time.js";

function shortSourceIcon(name) {
  const s = (name || "?")[0];
  return s.toUpperCase();
}

export function LiveTimeline({
  items,
  connected,
  unread,
  onClearUnread,
  realtimeEnabled,
}) {
  return (
    <div className="card bg-base-100 shadow-lg border border-base-300 h-full flex flex-col min-h-0">
      <div className="card-body p-4 gap-3 min-h-0 flex flex-col">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <h2 className="card-title text-base">实时动态</h2>
            <span
              className={`badge badge-xs ${connected ? "badge-success" : "badge-ghost"}`}
              title={realtimeEnabled ? "WebSocket 状态" : "实时模式已关闭"}
            >
              {realtimeEnabled ? (connected ? "在线" : "连接中") : "关闭"}
            </span>
          </div>
          {unread > 0 && (
            <button type="button" className="btn btn-xs btn-ghost gap-1" onClick={onClearUnread}>
              清除未读
              <span className="badge badge-error badge-sm">{unread > 99 ? "99+" : unread}</span>
            </button>
          )}
        </div>

        <div className="overflow-y-auto flex-1 space-y-2 pr-1">
          {(items || []).map((a, idx) => (
            <div key={`${a.url}-${idx}`} className="live-enter rounded-xl border border-base-300 bg-base-200/40 px-3 py-2">
              <div className="flex gap-2">
                <div className="avatar placeholder shrink-0">
                  <div className="bg-neutral text-neutral-content rounded-full w-8">
                    <span className="text-xs">{shortSourceIcon(a.source)}</span>
                  </div>
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex justify-between gap-2 items-start">
                    <span className="badge badge-outline badge-xs truncate max-w-[7rem]">{a.source}</span>
                    <span className="text-[10px] text-base-content/60 whitespace-nowrap">
                      {relativeTime(a.fetched_at || a.published_at)}
                    </span>
                  </div>
                  <a href={a.url} target="_blank" rel="noreferrer" className="link link-hover text-sm leading-snug block mt-1">
                    {a.title}
                  </a>
                </div>
              </div>
            </div>
          ))}

          {(!items || items.length === 0) && (
            <p className="text-sm text-base-content/60 py-6 text-center">
              {realtimeEnabled ? "等待抓取推送…（可先手动刷新后端）" : "开启顶部「实时」以订阅 WebSocket"}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
