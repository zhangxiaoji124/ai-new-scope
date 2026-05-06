import { useCallback, useEffect, useState } from "react";
import { apiUrl } from "../api.js";

export function useNewsFeed({ search, sourceFilter, pageSize = 16 }) {
  const [items, setItems] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchPage = useCallback(
    async (nextPage, mode = "replace") => {
      setLoading(true);
      setError(null);
      try {
        const params = new URLSearchParams({
          page: String(nextPage),
          page_size: String(pageSize),
        });
        if (search) params.set("search", search);
        if (sourceFilter) params.set("source", sourceFilter);

        const res = await fetch(apiUrl(`/api/news?${params.toString()}`));
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();

        setTotalPages(data.total_pages || 1);
        setPage(nextPage);

        setItems((prev) => {
          if (mode === "replace") return data.items || [];
          const seen = new Set(prev.map((a) => a.url));
          const merged = [...prev];
          for (const a of data.items || []) {
            if (!seen.has(a.url)) {
              seen.add(a.url);
              merged.push(a);
            }
          }
          return merged;
        });
      } catch (e) {
        setError(e.message || String(e));
      } finally {
        setLoading(false);
      }
    },
    [pageSize, search, sourceFilter],
  );

  useEffect(() => {
    setPage(1);
    fetchPage(1, "replace");
  }, [fetchPage]);

  const loadMore = useCallback(async () => {
    if (loading) return;
    if (page >= totalPages) return;
    await fetchPage(page + 1, "append");
  }, [fetchPage, loading, page, totalPages]);

  const prependArticles = useCallback((incoming) => {
    if (!incoming?.length) return;
    setItems((prev) => {
      const seen = new Set(prev.map((a) => a.url));
      const next = [];
      for (const a of incoming) {
        if (a?.url && !seen.has(a.url)) {
          seen.add(a.url);
          next.push(a);
        }
      }
      return [...next, ...prev];
    });
  }, []);

  return {
    items,
    loading,
    error,
    page,
    totalPages,
    reload: () => fetchPage(1, "replace"),
    loadMore,
    prependArticles,
  };
}
