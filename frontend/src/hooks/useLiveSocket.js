import { useEffect, useRef, useState } from "react";
import { wsUrl } from "../api.js";

const MAX_ITEMS = 30;

export function useLiveSocket(enabled, onBatch) {
  const [connected, setConnected] = useState(false);
  const [timeline, setTimeline] = useState([]);
  const [unread, setUnread] = useState(0);
  const wsRef = useRef(null);
  const pingRef = useRef(null);
  const onBatchRef = useRef(onBatch);
  onBatchRef.current = onBatch;

  useEffect(() => {
    if (!enabled) {
      setConnected(false);
      wsRef.current?.close();
      wsRef.current = null;
      if (pingRef.current) clearInterval(pingRef.current);
      pingRef.current = null;
      return;
    }

    const url = wsUrl("/api/ws");
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => {
      setConnected(true);
      pingRef.current = setInterval(() => {
        if (ws.readyState === WebSocket.OPEN) ws.send("ping");
      }, 25000);
    };

    ws.onclose = () => {
      setConnected(false);
      if (pingRef.current) clearInterval(pingRef.current);
      pingRef.current = null;
    };

    ws.onerror = () => {
      setConnected(false);
    };

    ws.onmessage = (ev) => {
      const text = ev.data;
      if (text === "pong") return;

      let batch = [];
      try {
        batch = JSON.parse(text);
      } catch {
        return;
      }
      if (!Array.isArray(batch) || batch.length === 0) return;

      setTimeline((prev) => {
        const merged = [...batch, ...prev];
        const seen = new Set();
        const deduped = [];
        for (const a of merged) {
          if (!a?.url || seen.has(a.url)) continue;
          seen.add(a.url);
          deduped.push(a);
          if (deduped.length >= MAX_ITEMS) break;
        }
        return deduped;
      });

      setUnread((u) => u + batch.length);
      onBatchRef.current?.(batch);
    };

    return () => {
      if (pingRef.current) clearInterval(pingRef.current);
      pingRef.current = null;
      ws.close();
      wsRef.current = null;
    };
  }, [enabled]);

  const clearUnread = () => setUnread(0);

  return { connected, timeline, unread, clearUnread };
}
