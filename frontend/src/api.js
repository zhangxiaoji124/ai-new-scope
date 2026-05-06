/**
 * API / WebSocket 地址拼接。
 * 开发环境可不配置 VITE_API_BASE_URL，走 Vite 代理（同源 /api）。
 */
export function apiUrl(path) {
  const base = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
  const p = path.startsWith("/") ? path : `/${path}`;
  if (!base) return p;
  return `${base}${p}`;
}

export function wsUrl(path) {
  const p = path.startsWith("/") ? path : `/${path}`;
  const base = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
  if (!base) {
    const wsProto = window.location.protocol === "https:" ? "wss:" : "ws:";
    return `${wsProto}//${window.location.host}${p}`;
  }
  const u = new URL(base.startsWith("http") ? base : `http://${base}`);
  const wsProto = u.protocol === "https:" ? "wss:" : "ws:";
  return `${wsProto}//${u.host}${p}`;
}
