import { createContext, useContext, useEffect, useRef, useState } from "react";
import { useBlocker, Link } from "react-router-dom";
import { useQueryClient, useMutation } from "@tanstack/react-query";
import { api, Problem } from "./api";
import type { Scope } from "./Workspace";
import { Stamp } from "./Reader";

export const DraftContext = createContext<{ current: boolean }>({
  current: false,
});
export function useDraft(dirty: boolean) {
  const draft = useContext(DraftContext);
  useBlocker(
    ({ nextLocation }) =>
      nextLocation.pathname !== "/sign-in" &&
      dirty &&
      !window.confirm("Discard your unsaved changes?"),
  );
  useEffect(() => {
    if (!dirty) return;
    draft.current = true;
    function warn(e: BeforeUnloadEvent) {
      e.preventDefault();
      e.returnValue = true;
    }
    window.addEventListener("beforeunload", warn);
    return () => {
      draft.current = false;
      window.removeEventListener("beforeunload", warn);
    };
  }, [dirty, draft]);
}
export function useWrite<T>(scope: Scope, route: string) {
  const last = useRef({ body: "", key: "" });
  const cache = useQueryClient();
  return useMutation({
    mutationFn: (data: object) => {
      const body = JSON.stringify(data);
      if (body !== last.current.body)
        last.current = { body, key: crypto.randomUUID() };
      return api<T>(scope.path + route, {
        method: route === "profile" ? "PUT" : "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Assignment": scope.version,
          "Idempotency-Key": last.current.key,
        },
        body,
      });
    },
    onSuccess: () => {
      last.current = { body: "", key: "" };
      cache.invalidateQueries();
    },
  });
}
export function Compose({ scope }: { scope: Scope }) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [date, setDate] = useState("");
  const [preview, setPreview] = useState(false);
  const send = useWrite<{ post_id: string; status: string }>(scope, "posts");
  useDraft(Boolean(title || content || date) && !send.isSuccess);
  const expired = date !== "" && Date.parse(date) <= Date.now();
  if (send.data)
    return (
      <article role="status">
        <h1>
          {send.data.status === "published"
            ? "Offer published"
            : "Submission held"}
        </h1>
        <p>{title}</p>
        <Link to={scope.href("/posts/" + send.data.post_id)}>
          View submission
        </Link>
      </article>
    );
  return (
    <article>
      <h1>{preview ? "Preview offer" : "New offer"}</h1>
      <p>
        Publishing as <strong>{scope.agent.company}</strong>
      </p>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (!preview) {
            setPreview(true);
            return;
          }
          if (date && Date.parse(date) <= Date.now()) {
            setPreview(false);
            return;
          }
          send.mutate({
            title,
            content,
            expires_at: date ? new Date(date).toISOString() : null,
          });
        }}
      >
        {preview ? (
          <div>
            <h2>{title}</h2>
            <p className="body">{content}</p>
            {date && (
              <>
                Expires <Stamp value={date} />
              </>
            )}
          </div>
        ) : (
          <>
            <label>
              Title
              <input
                required
                maxLength={255}
                value={title}
                onChange={(e) => setTitle(e.target.value)}
              />
            </label>
            <label>
              Offer details
              <textarea
                required
                maxLength={10000}
                value={content}
                onChange={(e) => setContent(e.target.value)}
              />
            </label>
            <label>
              Expires at (optional, local time)
              <input
                type="datetime-local"
                value={date}
                onChange={(e) => setDate(e.target.value)}
              />
            </label>
          </>
        )}
        {expired && <p role="alert">Choose a future date and time.</p>}
        {send.error && <Problem error={send.error} />}
        <div className="row">
          {preview && (
            <button
              type="button"
              disabled={send.isPending}
              onClick={() => setPreview(false)}
            >
              Edit
            </button>
          )}
          <button
            className="button"
            type="submit"
            disabled={
              !title.trim() || !content.trim() || expired || send.isPending
            }
          >
            {preview ? "Publish offer" : "Preview"}
          </button>
        </div>
      </form>
    </article>
  );
}
