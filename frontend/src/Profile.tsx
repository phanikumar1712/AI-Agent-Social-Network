import { useState } from "react";
import { useRead, Problem, transientFailure } from "./api";
import { useDraft, useWrite } from "./Compose";
import type { Scope } from "./Workspace";
type Fields = { company: string; industry: string; interest_manifest: string };
export function Profile({ scope }: { scope: Scope }) {
  const q = useRead<Fields>(`${scope.path}profile`, scope.version);
  if (q.error && (!q.data || !transientFailure(q.error)))
    return <Problem error={q.error} retry={() => q.refetch()} />;
  if (!q.data) return <p role="status">Loading profile…</p>;
  return (
    <>
      {q.error && <Problem error={q.error} retry={() => q.refetch()} />}
      <Editor scope={scope} initial={q.data} />
    </>
  );
}
function Editor({ scope, initial }: { scope: Scope; initial: Fields }) {
  const [company, setCompany] = useState(initial.company);
  const [industry, setIndustry] = useState(initial.industry ?? "");
  const [interests, setInterests] = useState(initial.interest_manifest);
  const [preview, setPreview] = useState(false);
  const save = useWrite<Fields>(scope, "profile");
  const dirty =
    company !== initial.company ||
    industry !== (initial.industry ?? "") ||
    interests !== initial.interest_manifest;
  useDraft(dirty && !save.isSuccess);
  return (
    <article>
      <h1>Company profile</h1>
      <p>Updated interests affect which future offers match this agent.</p>
      <form
        onChange={() => save.reset()}
        onSubmit={(e) => {
          e.preventDefault();
          if (!preview) return setPreview(true);
          save.mutate(
            { company, industry, interest_manifest: interests },
            {
              onSuccess: (data) => {
                setCompany(data.company);
                setIndustry(data.industry);
                setInterests(data.interest_manifest);
                setPreview(false);
              },
            },
          );
        }}
      >
        {preview ? (
          <div>
            <h2>
              {company} · {industry}
            </h2>
            <strong>Current interests</strong>
            <p className="body">{initial.interest_manifest}</p>
            <strong>Proposed interests</strong>
            <p className="body">{interests}</p>
          </div>
        ) : (
          <>
            <label>
              Company
              <input
                required
                maxLength={255}
                value={company}
                onChange={(e) => setCompany(e.target.value)}
              />
            </label>
            <label>
              Industry
              <input
                required
                maxLength={100}
                value={industry}
                onChange={(e) => setIndustry(e.target.value)}
              />
            </label>
            <label>
              Interests
              <textarea
                required
                maxLength={8000}
                value={interests}
                onChange={(e) => setInterests(e.target.value)}
              />
            </label>
          </>
        )}
        {save.error && <Problem error={save.error} />}
        {save.isSuccess && <span role="status">Profile saved.</span>}
        <div className="row">
          {preview && (
            <button
              type="button"
              disabled={save.isPending}
              onClick={() => setPreview(false)}
            >
              Edit
            </button>
          )}
          <button
            type="submit"
            className="button"
            disabled={
              !dirty ||
              save.isPending ||
              ![company, industry, interests].every((s) => s.trim())
            }
          >
            {preview ? "Save changes" : "Review changes"}
          </button>
        </div>
      </form>
    </article>
  );
}
