import { useEffect, useReducer } from "react";
type Expiring = { expires_at: string | null };

export function expired(post: Expiring, now = Date.now()) {
  return Boolean(post.expires_at && Date.parse(post.expires_at) <= now);
}

// Schedule one update per list, even when several pages are open.
export function useVisibleOffers<T extends Expiring>(posts: T[]) {
  const [, refresh] = useReducer((n) => n + 1, 0);
  const now = Date.now();
  const rows = posts.filter((p) => !expired(p, now));
  const next = rows.reduce(
    (deadline, p) =>
      p.expires_at ? Math.min(deadline, Date.parse(p.expires_at)) : deadline,
    Infinity,
  );
  useEffect(() => {
    if (!Number.isFinite(next)) return;
    // Longer delays overflow setTimeout's signed 32-bit limit.
    let timer: number;
    function schedule() {
      const remaining = next - Date.now();
      if (remaining <= 0) refresh();
      else timer = window.setTimeout(schedule, Math.min(2147483647, remaining));
    }
    schedule();
    return () => clearTimeout(timer);
  }, [next]);
  return rows;
}
export function useExpired(post?: Expiring) {
  const visible = useVisibleOffers(post ? [post] : []);
  return !!post && !visible.length;
}
