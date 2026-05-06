import { useEffect, useRef } from "react";

/**
 * 当 sentinel 进入视口（靠近底部）时触发回调，用于无限滚动。
 */
export function useNearViewportBottom(onNearBottom, { rootMargin = "240px", enabled = true } = {}) {
  const sentinelRef = useRef(null);

  useEffect(() => {
    if (!enabled) return;
    const el = sentinelRef.current;
    if (!el) return;

    const observer = new IntersectionObserver(
      (entries) => {
        const hit = entries.some((e) => e.isIntersecting);
        if (hit) onNearBottom();
      },
      { root: null, rootMargin, threshold: 0.01 },
    );

    observer.observe(el);
    return () => observer.disconnect();
  }, [onNearBottom, rootMargin, enabled]);

  return sentinelRef;
}
