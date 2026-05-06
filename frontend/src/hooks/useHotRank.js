import { useCallback, useEffect, useState } from "react";
import { apiUrl } from "../api.js";

export function useHotRank(topN = 20) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch(apiUrl(`/api/news/hot?top_n=${topN}`));
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      setItems(data.items || []);
    } catch {
      setItems([]);
    } finally {
      setLoading(false);
    }
  }, [topN]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return { items, loading, refresh };
}
