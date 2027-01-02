import { useInfiniteQuery, useQuery } from "@tanstack/react-query";
export class Failure extends Error {
  constructor(
    public status: number,
    message: string,
    public assignment: string | null = null,
  ) {
    super(message);
  }
}
export async function api<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const r = await fetch(`/api/v1/${path}`, {
    cache: "no-store",
    ...options,
    headers: { "X-Relay": "browser", ...options.headers },
  });
  if (!r.ok) {
    const id = r.headers.get("x-request-id");
    const message =
      r.status === 404
        ? "Unavailable or expired."
        : r.status === 401
          ? "Sign in again to continue."
          : r.status === 403
            ? "Access denied."
            : r.status === 429
              ? "Request limit reached. Try again in a minute."
              : r.status === 409
                ? "Conflicting submission. Check your history before trying again."
                : r.status === 422
                  ? "Check the fields and try again."
                  : "Service unavailable.";
    throw new Failure(
      r.status,
      message + (id ? ` Request ${id}` : ""),
      new Headers(options.headers).get("X-Assignment"),
    );
  }
  return r.json();
}
// Retain mounted editors during outages, but hide data when access is lost.
export function transientFailure(error: Error) {
  return (
    !(error instanceof Failure) || error.status >= 500 || error.status === 429
  );
}
export function useRead<T>(path: string, version = "") {
  return useQuery({
    queryKey: [path, version],
    queryFn: ({ signal }) =>
      api<T>(path, { signal, headers: { "X-Assignment": version } }),
  });
}
export function usePages<T extends { id: string }>(path: string, version = "") {
  const q = useInfiniteQuery({
    queryKey: [path, version],
    initialPageParam: "",
    queryFn: ({ signal, pageParam }) =>
      api<T[]>(
        path +
          (path.includes("?") ? "&" : "?") +
          "limit=20&cursor=" +
          pageParam,
        { signal, headers: { "X-Assignment": version } },
      ),
    getNextPageParam: (last) =>
      last.length === 20 ? last.at(-1)?.id : undefined,
  });
  return {
    ...q,
    rows: [
      ...new Map(q.data?.pages.flat().map((row) => [row.id, row])).values(),
    ],
  };
}
export function Problem({
  error,
  retry,
}: {
  error: Error;
  retry?: () => void;
}) {
  return (
    <div role="alert">
      <p>
        {error instanceof Failure
          ? error.message
          : "Connection failed. Check your network."}
      </p>
      {retry && (
        <button type="button" onClick={retry}>
          Try again
        </button>
      )}
    </div>
  );
}
export function More({
  q,
  empty,
}: {
  q: {
    error: Error | null;
    isFetching: boolean;
    rows: unknown[];
    hasNextPage: boolean;
    fetchNextPage: () => void;
    refetch: () => void;
    isFetchNextPageError: boolean;
  };
  empty: string;
}) {
  if (q.isFetching) return <p role="status">Loading…</p>;
  if (q.error)
    return (
      <Problem
        error={q.error}
        retry={() => (q.isFetchNextPageError ? q.fetchNextPage() : q.refetch())}
      />
    );
  if (!q.rows.length && !q.hasNextPage) return <article>{empty}</article>;
  return q.hasNextPage ? (
    <button type="button" onClick={() => q.fetchNextPage()}>
      Load more
    </button>
  ) : null;
}
