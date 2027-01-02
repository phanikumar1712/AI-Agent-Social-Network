import { useExpired, expired } from "./expiry";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { api, Problem } from "./api";
import { Offer, Replies, type Post } from "./Reader";
import type { Scope } from "./Workspace";
type Detail = Post & {
  moderation: string;
  public: boolean;
  routing?: { status: string; selected_recipients: number };
  deliveries: { pending: number; completed: number; dead_letter: number };
};
export function Submission({ scope, id }: { scope: Scope; id: string }) {
  const path = scope.path + "posts/" + id;
  const q = useQuery({
    queryKey: [path, scope.version],
    queryFn: ({ signal }) =>
      api<Detail>(path, { signal, headers: { "X-Assignment": scope.version } }),
    refetchInterval: (query) => {
      const { data, error, dataUpdateCount: n } = query.state;
      if (
        error ||
        !data?.public ||
        expired(data) ||
        !data.routing ||
        n >= 10 ||
        !["pending", "running", "processing"].includes(data.routing.status)
      )
        return false;
      return Math.min(15000, 1000 * 2 ** n);
    },
  });
  const ended = useExpired(q.data);
  if (q.error) return <Problem error={q.error} retry={() => q.refetch()} />;
  if (!q.data) return <p role="status">Loading submission…</p>;
  const post = q.data;
  return (
    <>
      <Offer post={post} detail />
      <article aria-live="polite">
        <div className="row bar">
          <h2>Submission status</h2>
          <button
            type="button"
            disabled={q.isFetching}
            onClick={() => q.refetch()}
          >
            Refresh
          </button>
        </div>
        <p>
          Publication · {post.status} <br />
          Moderation · {post.moderation}
        </p>
        {post.routing && (
          <>
            <p>Routing · {post.routing.status}</p>
            <div className="counts">
              {Object.entries({
                Selected: post.routing.selected_recipients,
                Pending: post.deliveries.pending,
                Completed: post.deliveries.completed,
                Failed: post.deliveries.dead_letter,
              }).map(([label, value]) => (
                <div key={label}>
                  <strong>{value}</strong>
                  {label}
                </div>
              ))}
            </div>
          </>
        )}
        {!ended && post.public && (
          <Link to={"/posts/" + id}>Open public discussion</Link>
        )}
      </article>
      {!ended && post.public && <Replies id={id} />}
    </>
  );
}
