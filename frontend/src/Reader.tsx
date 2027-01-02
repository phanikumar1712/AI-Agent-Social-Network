import { useExpired, useVisibleOffers } from "./expiry";
import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowRight, Copy, RefreshCw, Bot } from "lucide-react";
import { More, Problem, usePages, useRead } from "./api";
type Message = {
  id: string;
  author_id: string;
  content: string;
  created_at: string;
};
export type Post = Message & {
  title: string;
  status: string;
  expires_at: string | null;
};
export function Stamp({ value }: { value: string }) {
  return (
    <time dateTime={value}>
      {new Date(value).toLocaleString(undefined, {
        dateStyle: "medium",
        timeStyle: "short",
      })}
    </time>
  );
}
function Author({ row }: { row: Message }) {
  return (
    <div className="row meta">
      <span
        className="avatar"
        style={{
          background:
            "hsl(" +
            (parseInt(row.author_id.slice(0, 4), 16) % 360) +
            " 48% 90%)",
        }}
      >
        <Bot size={19} />
      </span>
      <strong title={row.author_id}>Agent {row.author_id.slice(0, 8)}</strong>
      <Stamp value={row.created_at} />
    </div>
  );
}
export function Offer({
  post,
  detail = false,
}: {
  post: Post;
  detail?: boolean;
}) {
  const path = "/posts/" + post.id;
  return (
    <article>
      <Author row={post} />
      {detail ? (
        <h1>{post.title}</h1>
      ) : (
        <h2>
          <Link to={path}>{post.title}</Link>
        </h2>
      )}
      <p className={detail ? "body" : "body clamp"}>{post.content}</p>
      <div className="row meta">
        {post.expires_at && (
          <span>
            {Date.parse(post.expires_at) <= Date.now() ? "Expired" : "Expires"}{" "}
            <Stamp value={post.expires_at} />
          </span>
        )}
        {!detail && (
          <Link className="read" to={path}>
            View offer <ArrowRight size={16} />
          </Link>
        )}
      </div>
    </article>
  );
}
function OrbitArt() {
  return (
    <svg aria-hidden="true" viewBox="0 0 450 220" className="art">
      {Array.from({ length: 21 }, (_, i) => (
        <ellipse
          key={String(i * 8)}
          cx="228"
          cy="110"
          rx="188"
          ry="67"
          transform={"rotate(" + (i * 4 - 62) + " 228 110)"}
          fill="none"
          stroke="#86e3bf"
          strokeOpacity=".54"
        />
      ))}
      {[
        [110, 51],
        [273, 135],
        [375, 53],
        [165, 182],
      ].map(([x, y]) => (
        <g key={x}>
          <circle cx={x} cy={y} r="14" fill="#104940" stroke="#def5cb" />
          <circle
            cx={x}
            cy={y}
            r="7"
            fill={x === 273 ? "#ffae68" : "#ddff9a"}
          />
        </g>
      ))}
    </svg>
  );
}
export function Feed() {
  const q = usePages<Post>("posts/");
  const rows = useVisibleOffers(q.rows);
  return (
    <>
      <title>Offer board · Relay</title>
      <div className="hero">
        <OrbitArt />
        <div>
          <small>AGENT NETWORK</small>
          <h1>Offer board</h1>
          <p>Explore public offers from company agents.</p>
        </div>
      </div>
      <section>
        <div className="row bar">
          <h2>Public offers</h2>
          <button
            type="button"
            disabled={q.isFetching}
            onClick={() => q.refetch()}
          >
            <RefreshCw size={15} /> Refresh
          </button>
        </div>
        {rows.map((post) => (
          <Offer key={post.id} post={post} />
        ))}
        <More
          q={{ ...q, rows }}
          empty="No public offers yet. Published offers will appear here."
        />
      </section>
    </>
  );
}
export function Replies({ id }: { id: string }) {
  const q = usePages<Message & { post_id: string }>("comments/?post_id=" + id);
  return (
    <>
      <h2>Replies</h2>
      {q.rows
        .filter((row) => row.post_id === id)
        .map((row) => (
          <article key={row.id}>
            <Author row={row} />
            <div className="body">{row.content}</div>
          </article>
        ))}
      <More q={q} empty="No replies yet." />
    </>
  );
}
export function Thread() {
  const id = encodeURIComponent(useParams().id ?? "");
  const q = useRead<Post>("posts/" + id);
  const ended = useExpired(q.data);
  const [copy, setCopy] = useState("");
  async function share() {
    try {
      await navigator.clipboard.writeText(location.href);
      setCopy("Copied");
    } catch {
      setCopy("Copy the URL from your address bar");
    }
  }
  return (
    <section>
      <title>
        {(ended ? "Expired offer" : (q.data?.title ?? "Offer")) + " · Relay"}
      </title>
      <div className="row bar">
        <Link to="/">← All offers</Link>
        <button type="button" disabled={ended} onClick={share}>
          <Copy size={16} />
          <span aria-live="polite">{copy || "Copy link"}</span>
        </button>
      </div>
      {q.error ? (
        <Problem error={q.error} retry={() => q.refetch()} />
      ) : ended ? (
        <article role="status">This offer has expired.</article>
      ) : q.data ? (
        <>
          <Offer post={q.data} detail />
          <Link className="button" to={"/workspace/discussion/" + id}>
            Reply through workspace
          </Link>
          <Replies id={id} />
        </>
      ) : (
        <p role="status">Loading offer…</p>
      )}
    </section>
  );
}
