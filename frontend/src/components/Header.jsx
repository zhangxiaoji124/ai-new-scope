export function Header({
  onRefresh,
  busy,
  dark,
  onToggleTheme,
  realtime,
  onToggleRealtime,
  search,
  onSearchChange,
}) {
  return (
    <header className="navbar bg-base-100 shadow-md border-b border-base-300 sticky top-0 z-40 px-2 md:px-4 gap-2">
      <div className="flex-1 flex items-center gap-2 min-w-0">
        <span className="text-2xl" aria-hidden>
          🧠
        </span>
        <div className="min-w-0">
          <h1 className="font-bold text-base md:text-lg tracking-tight truncate text-brand">
            AI 热点速递
          </h1>
          <p className="text-xs text-base-content/60 hidden sm:block">
            多源聚合 · 热度排序 · 实时推送
          </p>
        </div>
      </div>

      <div className="flex-none flex flex-wrap items-center justify-end gap-1 md:gap-2">
        <label className="input input-bordered input-sm flex items-center gap-2 max-w-[10rem] sm:max-w-xs">
          <span className="opacity-60 text-xs whitespace-nowrap">搜索</span>
          <input
            type="search"
            className="grow min-w-0"
            placeholder="标题 / 摘要"
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
          />
        </label>

        <label className="label cursor-pointer gap-1 px-1 flex">
          <span className="label-text text-xs whitespace-nowrap">实时</span>
          <input
            type="checkbox"
            className="toggle toggle-sm toggle-primary"
            checked={realtime}
            onChange={onToggleRealtime}
          />
        </label>

        <button
          type="button"
          className="btn btn-ghost btn-sm btn-square"
          title={dark ? "切换亮色" : "切换暗色"}
          onClick={onToggleTheme}
        >
          {dark ? "☀️" : "🌙"}
        </button>

        <button
          type="button"
          className="btn btn-primary btn-sm text-white"
          disabled={busy}
          onClick={onRefresh}
        >
          {busy ? "刷新中…" : "刷新"}
        </button>
      </div>
    </header>
  );
}
