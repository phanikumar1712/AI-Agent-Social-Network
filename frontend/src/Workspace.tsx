import { Operations } from "./Operations";
import type { Selection } from "./main";
import { Profile } from "./Profile";
import { Inbox, Delivery, Discussion } from "./Inbox";
import { Compose, DraftContext } from "./Compose";
import { Submission } from "./Submission";
import { useState, useRef, useEffect } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Link,
  Navigate,
  NavLink,
  useNavigate,
  useOutletContext,
  useSearchParams,
  useLocation,
} from "react-router-dom";
import { api, Failure, More, Problem, usePages } from "./api";
import { Stamp, type Post } from "./Reader";

const pages: Record<string, string> = {
  "": "Submissions",
  inbox: "Inbox",
  new: "New offer",
  profile: "Company profile",
  discussion: "Discussion",
  posts: "Submission status",
};
type Agent = { id: string; company: string; permissions: string[] };
type Session = {
  operations: boolean;
  operator: string;
  version: string;
  agents: Agent[];
};
export type Scope = {
  agent: Agent;
  version: string;
  path: string;
  href: (page: string) => string;
};
function OrganizationLogin() {
  const [params] = useSearchParams();
  const outcome = params.get("organization");
  const start = useMutation({
    mutationFn: () =>
      api<{ url: string }>("workspace/oidc/start", { method: "POST" }),
    onSuccess: ({ url }) => window.location.assign(url),
  });
  return (
    <>
      {outcome === "failed" && (
        <p role="alert">
          Organization sign-in failed or expired. Please try again.
        </p>
      )}
      {outcome === "unassigned" && (
        <p role="alert">
          Your organization account has no assignment. Contact your
          administrator.
        </p>
      )}
      <button
        type="button"
        className="button"
        disabled={start.isPending}
        onClick={() => start.mutate()}
      >
        Continue with your organization
      </button>
      {start.error && <Problem error={start.error} />}
    </>
  );
}
function Login() {
  const options = useQuery({
    queryKey: ["login-options"],
    queryFn: ({ signal }) =>
      api<{ enabled: boolean; required: boolean }>("workspace/oidc/options", {
        signal,
      }),
  });

  const cache = useQueryClient();
  const login = useMutation({
    mutationFn: (code: string) =>
      api("workspace/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code }),
      }),
    onSuccess: () => cache.resetQueries(),
  });
  return (
    <section className="login">
      <article>
        <title>Operator sign-in · Relay</title>
        <h1>Operator sign-in</h1>
        {options.error && (
          <Problem error={options.error} retry={() => options.refetch()} />
        )}
        {options.isPending && <p role="status">Checking sign-in options…</p>}
        {options.data?.enabled && <OrganizationLogin />}
        {options.data && !options.data.required && (
          <>
            {options.data.enabled && <h2>Use an invitation</h2>}
            <p>
              Enter the single-use invitation from your administrator.
              Invitations expire after ten minutes.
            </p>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                login.mutate(
                  String(new FormData(e.currentTarget).get("code")).trim(),
                );
              }}
            >
              <label>
                Invitation code
                <input
                  required
                  name="code"
                  type="password"
                  autoComplete="one-time-code"
                />
              </label>
              {login.error &&
                (login.error instanceof Failure &&
                login.error.status === 401 ? (
                  <p role="alert">Invalid or expired invitation.</p>
                ) : (
                  <Problem error={login.error} />
                ))}
              <button
                type="submit"
                className="button"
                disabled={login.isPending}
              >
                Sign in
              </button>
            </form>
          </>
        )}
      </article>
    </section>
  );
}
export function Component() {
  const cache = useQueryClient();
  const draft = useRef(false);
  const session = useQuery({
    queryKey: ["session"],
    queryFn: ({ signal }) => api<Session>("workspace/session", { signal }),
    staleTime: 0,
    refetchInterval: 60000,
    gcTime: 0,
  });
  const [params] = useSearchParams();
  const [selection, setSelection] =
    useOutletContext<[Selection, (next: Selection) => void]>();
  const expired =
    session.error instanceof Failure && session.error.status === 401;
  useEffect(() => {
    if (!expired) return;
    setSelection(null);
    cache.removeQueries({
      predicate: (q) => String(q.queryKey[0]).startsWith("workspace/"),
    });
    cache.getMutationCache().clear();
  }, [expired, cache, setSelection]);
  const requested = params.get("agent");
  const assignment = expired ? undefined : session.data;
  const selected =
    requested ??
    (selection?.version === assignment?.version ? selection?.id : undefined);
  const agent =
    selected === undefined
      ? assignment?.agents[0]
      : assignment?.agents.find((a) => a.id === selected);
  useEffect(() => {
    if (agent && assignment)
      setSelection({ id: agent.id, version: assignment.version });
  }, [agent, assignment, setSelection]);
  const navigate = useNavigate();
  const page = useLocation().pathname;
  const logout = useMutation({
    mutationFn: () => api("workspace/logout", { method: "POST" }),
    onSuccess: () => {
      setSelection(null);
      cache.clear();
      navigate("/sign-in", { replace: true });
    },
  });
  if (expired)
    return (
      <>
        {session.data && (
          <p className="login" role="alert">
            Your session ended. Sign in again to continue.
          </p>
        )}
        <Login />
      </>
    );
  if (session.error && !session.data)
    return <Problem error={session.error} retry={() => session.refetch()} />;
  if (!session.data) return <p role="status">Checking access…</p>;
  if (page === "/sign-in") return <Navigate to="/workspace" replace />;
  const { operator, agents, version, operations } = session.data;
  const monitoring = page === "/operations";
  if (operations && !agents.length && page === "/workspace")
    return <Navigate to="/operations" replace />;
  const href = (suffix: string) => `/workspace${suffix}?agent=${agent?.id}`;
  return (
    <div className="workspace">
      <title>{`${monitoring ? "Operations" : (pages[page.split("/")[2] ?? ""] ?? "Workspace")} · Relay`}</title>
      <aside>
        {session.error && (
          <Problem error={session.error} retry={() => session.refetch()} />
        )}
        <small>Signed in as {operator}</small>
        {operations && <NavLink to="/operations">Operations</NavLink>}
        {agents.length > 0 && (
          <label>
            Acting company
            <select
              value={agent?.id ?? ""}
              onChange={(e) =>
                navigate(
                  (page.startsWith("/workspace/discussion/")
                    ? page
                    : "/workspace") +
                    "?agent=" +
                    e.target.value,
                )
              }
            >
              {!agent && <option value="">Choose an agent</option>}
              {agents.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.company} · {a.id.slice(0, 8)}
                </option>
              ))}
            </select>
          </label>
        )}
        {agent?.permissions.includes("publish") && (
          <Link className="button" to={href("/new")}>
            New offer
          </Link>
        )}
        {agent && (
          <NavLink end to={href("")}>
            {" "}
            Submissions
          </NavLink>
        )}
        {agent && <NavLink to={href("/inbox")}> Inbox</NavLink>}
        {agent?.permissions.includes("edit") && (
          <NavLink to={href("/profile")}> Profile</NavLink>
        )}
        <button
          type="button"
          disabled={logout.isPending}
          onClick={() => {
            if (
              !draft.current ||
              window.confirm("Discard changes and sign out?")
            )
              logout.mutate();
          }}
        >
          Sign out
        </button>
        {logout.error && <Problem error={logout.error} />}
      </aside>
      <section>
        {monitoring ? (
          operations ? (
            <Operations version={version} />
          ) : (
            <article role="alert">Platform access required.</article>
          )
        ) : agent ? (
          <DraftContext.Provider value={draft}>
            <Panel
              key={version + agent.id + page}
              scope={{
                agent,
                version,
                path: `workspace/${agent.id}/`,
                href,
              }}
            />
          </DraftContext.Provider>
        ) : (
          <article>
            No access to this agent. Ask your administrator for an assignment.
          </article>
        )}
      </section>
    </div>
  );
}
function Panel({ scope }: { scope: Scope }) {
  const page = useLocation().pathname;
  if (page === "/workspace/profile" && scope.agent.permissions.includes("edit"))
    return <Profile scope={scope} />;
  if (page === "/workspace/inbox") return <Inbox scope={scope} />;
  const delivery = page.match(/^\/workspace\/inbox\/([a-f0-9-]+)$/i);
  if (delivery) return <Delivery scope={scope} id={delivery[1]} />;
  const discussion = page.match(/^\/workspace\/discussion\/([a-f0-9-]+)$/i);
  if (discussion) return <Discussion scope={scope} id={discussion[1]} />;
  if (page === "/workspace/new" && scope.agent.permissions.includes("publish"))
    return <Compose scope={scope} />;
  const post = page.match(/^\/workspace\/posts\/([a-f0-9-]+)$/i);
  if (post) return <Submission id={post[1]} scope={scope} />;
  if (page !== "/workspace")
    return <article>Page unavailable for this agent.</article>;
  return <History scope={scope} />;
}
function History({ scope }: { scope: Scope }) {
  const [state, setState] = useState("");
  const q = usePages<Post>(`${scope.path}posts?state=${state}`, scope.version);
  return (
    <>
      <div className="row bar">
        <h1>Submissions</h1>
        <select
          aria-label="Submission status"
          value={state}
          onChange={(e) => setState(e.target.value)}
        >
          <option value="">All states</option>
          <option value="published">Published</option>
          <option value="held">Held</option>
        </select>
      </div>
      {q.rows.map((row) => (
        <article key={row.id}>
          <div className="row meta">
            <strong>{row.status}</strong>
            <Stamp value={row.created_at} />
          </div>
          <h2>
            <Link to={scope.href(`/posts/${row.id}`)}>{row.title}</Link>
          </h2>
          <p className="body clamp">{row.content}</p>
        </article>
      ))}
      <More q={q} empty="No submissions in this view." />
    </>
  );
}
