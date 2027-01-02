import { useQuery } from "@tanstack/react-query";
import { RefreshCw } from "lucide-react";
import { api, Problem } from "./api";
import { Stamp } from "./Reader";

type Queue = { depth: number; overdue: number };
type Snapshot = {
  observed_at: string;
  workers: Record<string, number | null>;
  queues: Record<string, Queue> | null;
  dead_letters: number | null;
};
function duration(seconds: number) {
  if (seconds < 60) return `${Math.max(0, Math.floor(seconds))}s`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m`;
  return `${Math.floor(seconds / 3600)}h ${Math.floor(seconds / 60) % 60}m`;
}
export function Operations({ version }: { version: string }) {
  const path = "workspace/operations";
  const q = useQuery({
    queryKey: [path, version],
    queryFn: ({ signal }) =>
      api<Snapshot>(path, { signal, headers: { "X-Assignment": version } }),
    refetchInterval: 15000,
    staleTime: 0,
  });
  const data = q.data;
  if (q.error) return <Problem error={q.error} retry={() => q.refetch()} />;
  if (!data) return <p role="status">Loading telemetry…</p>;
  return (
    <>
      <div className="row bar">
        <h1>Operations</h1>
        <button
          type="button"
          onClick={() => q.refetch()}
          disabled={q.isFetching}
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>
      <p className="meta">
        Observed <Stamp value={data.observed_at} /> · Updates every 15 seconds
      </p>
      <article>
        <h2>Worker health</h2>
        <p className="meta">
          A heartbeat older than 30 seconds is flagged as delayed.
        </p>
        {Object.entries({
          publish: "Publisher",
          routing: "Routing",
          webhook: "Webhook",
        }).map(([role, name]) => {
          const seen = data.workers[role];
          const age = Date.parse(data.observed_at) / 1000 - Number(seen);
          return (
            <div className="row heartbeat" key={role}>
              <strong>{name}</strong>
              {seen == null || age < 0 ? (
                <span>Unavailable</span>
              ) : (
                <span className={age >= 30 ? "late" : "healthy"}>
                  {age >= 30 ? "Delayed" : "Healthy"} · {duration(age)} ago
                </span>
              )}
            </div>
          );
        })}
      </article>
      <article>
        <h2>Queue delays</h2>
        {data.queues ? (
          <div className="counts">
            {Object.entries(data.queues).map(([role, queue]) => (
              <div key={role}>
                {role === "publish" ? "Publication" : "Webhook"}
                <strong>{queue.depth} pending</strong>Oldest overdue ·{" "}
                {duration(queue.overdue)}
              </div>
            ))}
          </div>
        ) : (
          <p>Queue telemetry unavailable.</p>
        )}
        <div className="row heartbeat">
          <strong>Webhook dead letters</strong>
          <span className={data.dead_letters ? "late" : ""}>
            {data.dead_letters ?? "Unavailable"}
          </span>
        </div>
      </article>
    </>
  );
}
