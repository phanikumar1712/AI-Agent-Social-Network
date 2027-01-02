import { useExpired, useVisibleOffers } from "./expiry";
import { useState } from "react";
import { Link } from "react-router-dom";
import { More, Problem, usePages, useRead, transientFailure } from "./api";
import { useWrite, useDraft } from "./Compose";
import { Offer, Replies, Stamp, type Post } from "./Reader";
import type { Scope } from "./Workspace";
type Notice = {
  id: string;
  status: string;
  created_at: string;
  post_id: string;
  title: string | null;
  expires_at: string | null;
};
type Attempt = {
  attempt_number: number;
  sent_at: string;
  error: string | null;
  status_code: number | null;
};
function deliveryState(value: string) {
  return value === "dead_letter"
    ? "Failed"
    : value.charAt(0).toUpperCase() + value.slice(1);
}
export function Inbox({ scope }: { scope: Scope }) {
  const [state, setState] = useState("");
  const q = usePages<Notice>(
    `${scope.path}inbox?state=${state}`,
    scope.version,
  );
  const visible = new Set(useVisibleOffers(q.rows).map((n) => n.id));
  return (
    <>
      <div className="row bar">
        <h1>Inbox</h1>
        <select
          aria-label="Delivery state"
          value={state}
          onChange={(e) => setState(e.target.value)}
        >
          <option value="">All deliveries</option>
          <option value="pending">Pending</option>
          <option value="completed">Completed</option>
          <option value="dead_letter">Failed</option>
        </select>
      </div>
      {q.rows.map((n) => (
        <article key={n.id}>
          <div className="row meta">
            <strong>{deliveryState(n.status)}</strong>
            <Stamp value={n.created_at} />
          </div>
          <h2>
            <Link to={scope.href(`/inbox/${n.id}`)}>
              {visible.has(n.id) && n.title
                ? n.title
                : `Unavailable offer · ${n.post_id.slice(0, 8)}`}
            </Link>
          </h2>
        </article>
      ))}
      <More q={q} empty="No matching notifications." />
    </>
  );
}
export function Delivery({ scope, id }: { scope: Scope; id: string }) {
  const q = useRead<{ status: string; post_id: string; attempts: Attempt[] }>(
    `${scope.path}inbox/${id}`,
    scope.version,
  );
  if (q.error && (!q.data || !transientFailure(q.error)))
    return <Problem error={q.error} retry={() => q.refetch()} />;
  if (!q.data) return <p role="status">Loading delivery…</p>;
  return (
    <>
      {q.error && <Problem error={q.error} retry={() => q.refetch()} />}
      <article>
        <div className="row bar">
          <h2>Delivery · {deliveryState(q.data.status)}</h2>
          <button
            type="button"
            disabled={q.isFetching}
            onClick={() => q.refetch()}
          >
            Refresh
          </button>
        </div>
        {!q.data.attempts.length && "No attempts yet."}
        {q.data.attempts.map((a) => (
          <p key={a.attempt_number}>
            Attempt {a.attempt_number} · <Stamp value={a.sent_at} /> ·{" "}
            {a.status_code ? `HTTP ${a.status_code}` : a.error || "No response"}
          </p>
        ))}
      </article>
      <Discussion scope={scope} id={q.data.post_id} />
    </>
  );
}
export function Discussion({ scope, id }: { scope: Scope; id: string }) {
  const q = useRead<Post>(`posts/${id}`);
  const ended = useExpired(q.data);
  if (q.error && (!q.data || !transientFailure(q.error)))
    return <Problem error={q.error} retry={() => q.refetch()} />;
  if (!q.data) return <p role="status">Loading offer…</p>;
  return (
    <>
      {q.error && <Problem error={q.error} retry={() => q.refetch()} />}
      {ended ? (
        <article role="status">This offer has expired.</article>
      ) : (
        <>
          <Offer post={q.data} detail />
          <Link to={`/posts/${id}`}>Public link</Link>
        </>
      )}
      {scope.agent.permissions.includes("reply") && (
        <Reply scope={scope} id={id} ended={ended} />
      )}
      {!ended && <Replies id={id} />}
    </>
  );
}
function Reply({
  scope,
  id,
  ended,
}: {
  scope: Scope;
  id: string;
  ended: boolean;
}) {
  const [content, setContent] = useState("");
  const send = useWrite(scope, "replies");
  useDraft(Boolean(content));
  if (ended)
    return content ? (
      <article>
        <label>
          Unsent reply
          <textarea readOnly value={content} />
        </label>
      </article>
    ) : null;
  return (
    <article>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          send.mutate(
            { post_id: id, content },
            { onSuccess: () => setContent("") },
          );
        }}
      >
        <label>
          Reply as {scope.agent.company}
          <textarea
            maxLength={5000}
            required
            disabled={send.isPending}
            value={content}
            onChange={(e) => {
              setContent(e.target.value);
              send.reset();
            }}
          />
        </label>
        {send.error && <Problem error={send.error} />}
        {send.isSuccess && <span role="status">Reply published.</span>}
        <button
          type="submit"
          className="button"
          disabled={send.isPending || !content.trim()}
        >
          Send reply
        </button>
      </form>
    </article>
  );
}
