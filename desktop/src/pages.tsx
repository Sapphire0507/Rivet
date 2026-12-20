import { Board, Preview, OutputPage } from "./board";
import { Protocol } from "./evidence";
import { Skills } from "./skills";
import { Resources, Trials, Residency } from "./resources";
import { Picker } from "./interactions";
import { useEffect, useState, useMemo, type ReactNode } from "react";
import {
  ArrowRight,
  Check,
  FileCode2,
  RefreshCw,
  KeyRound,
  ChevronRight,
  Activity,
  Search,
  HardDrive,
  Cloud,
} from "lucide-react";
import {
  app,
  set,
  rpc,
  job,
  loadSession,
  clearTask,
  navigate,
  discover,
  refreshHome,
  problem,
  type Page,
} from "./runtime";
import { CopyText, Lines, Modal } from "./primitives";

const number = (v: number | null) => (v == null ? "—" : v.toLocaleString());
export function date(v: string) {
  return new Date(v).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
  });
}
function Filter({
  q,
  edit,
  what,
}: {
  q: string;
  edit: (s: string) => void;
  what: string;
}) {
  return (
    <label className="filter">
      <Search />
      <input
        type="search"
        placeholder={"Search " + what}
        aria-label={"Search " + what}
        value={q}
        onChange={(e) => edit(e.target.value)}
      />
    </label>
  );
}
function PageHead({ children }: { children?: ReactNode }) {
  return (
    <header className="pagehead">
      <h1>{app((s) => s.page)}</h1>
      {children}
    </header>
  );
}
function Sessions() {
  const [compare, choose] = useState<string[]>([]);
  const [comparing, toggle] = useState(false);
  const sessions = app((s) => s.home?.sessions || []),
    busy = app((s) => s.busy);
  const [q, edit] = useState(""),
    [limit, more] = useState(80);
  const filtered = useMemo(
    () =>
      sessions.filter((s) =>
        (s.title + s.model + s.id + s.status)
          .toLowerCase()
          .includes(q.toLowerCase()),
      ),
    [q, sessions],
  );
  return (
    <>
      <PageHead>
        <button
          disabled={!!busy}
          onClick={() => job("Refreshing", refreshHome)}
        >
          <RefreshCw />
          Refresh
        </button>
      </PageHead>
      {sessions.length >= 2 && (
        <>
          <button
            aria-pressed={comparing}
            onClick={() => {
              toggle(!comparing);
              choose([]);
            }}
          >
            {comparing ? "Finish comparison" : "Compare sessions"}
          </button>
          {comparing && (
            <>
              <p>
                Select two sessions below. Metrics cover each saved
                conversation.
              </p>
              <div className="compare-runs">
                {sessions
                  .filter((s) => compare.includes(s.id))
                  .map((s) => (
                    <section key={s.id}>
                      <strong>{s.title}</strong>
                      <p>
                        {s.model} · {s.status}
                      </p>
                      <dl>
                        {Object.entries({
                          "Reported tokens": s.tokens,
                          "Model steps": s.model_steps,
                          "Tool operations": s.operations,
                          "Failed tools": s.failed_tools,
                          "Recovery steps": s.recoveries,
                        }).map(([key, v]) => (
                          <div key={key}>
                            <dt>{key}</dt>
                            <dd>{number(v)}</dd>
                          </div>
                        ))}
                      </dl>
                    </section>
                  ))}
              </div>
            </>
          )}
        </>
      )}
      <Filter q={q} edit={edit} what="sessions" />
      {!sessions.length && (
        <p>Session history will appear after an agent run in this workspace.</p>
      )}
      {filtered.slice(0, limit).map((s) => (
        <button
          className="record"
          disabled={!!busy}
          key={s.id}
          data-session-id={s.id}
          aria-haspopup="menu"
          aria-pressed={comparing ? compare.includes(s.id) : undefined}
          onClick={() =>
            comparing
              ? choose(
                  compare.includes(s.id)
                    ? compare.filter((id) => id !== s.id)
                    : [...compare.slice(-1), s.id],
                )
              : loadSession(s.id)
          }
        >
          <div>
            <strong>{s.title}</strong>
            <small>
              {s.model} · {s.status} · {number(s.tokens)} tokens
            </small>
          </div>
          <small>{date(s.date)}</small>
          <ChevronRight />
        </button>
      ))}
      {filtered.length > limit && (
        <button onClick={() => more(limit + 80)}>Show more sessions</button>
      )}
      {sessions.length > 0 && !filtered.length && (
        <p>No sessions match your search.</p>
      )}
    </>
  );
}
function Usage() {
  const sessions = app((s) => s.home?.sessions);
  const [period, choose] = useState(0);
  const rows = (sessions || []).filter(
    (s) => !period || Date.parse(s.date) > Date.now() - period * 86400000,
  );
  const measured = rows.filter((s) => s.tokens != null);
  const sum = (field: "tokens" | "input" | "output") =>
    rows.some((r) => r[field] != null)
      ? rows.reduce((a, r) => a + (r[field] ?? 0), 0)
      : null;
  const byModel = new Map<string, number>();
  for (const row of measured)
    byModel.set(row.model, (byModel.get(row.model) || 0) + row.tokens!);
  const high = Math.max(1, ...byModel.values());
  return (
    <>
      <PageHead>
        <Picker
          label="Usage range"
          value={String(period)}
          change={(v) => choose(+v)}
          options={[
            ["0", "All time"],
            ["7", "Last 7 days"],
            ["30", "Last 30 days"],
          ]}
        />
      </PageHead>
      <p>
        Agent sessions in this workspace, grouped by last update. Standalone Ask
        requests and provider billing are excluded.
      </p>
      <Trials />
      <section className="meter">
        <h3>Reported tokens</h3>
        <strong>{number(sum("tokens"))}</strong>
        <div>
          {number(sum("input"))} input <b> / </b> {number(sum("output"))} output
        </div>
      </section>
      <h3>By session profile</h3>
      {!measured.length && <p>No recorded token totals for this period.</p>}
      {[...byModel]
        .sort((a, b) => b[1] - a[1])
        .map(([k, v]) => (
          <div className="bar" key={k}>
            <div>
              {k}
              <span>{number(v)}</span>
            </div>
            <div>
              <i style={{ width: (100 * v) / high + "%" }} />
            </div>
          </div>
        ))}
      <p>
        {measured.length} of {rows.length} sessions include token totals.
        Missing measurements are excluded.
      </p>
    </>
  );
}
function Models() {
  const catalog = app((s) => s.catalog),
    selected = app((s) => s.model),
    busy = app((s) => s.busy),
    draft = app((s) => s.draft);
  const [q, edit] = useState("");
  const filtered = catalog?.models.filter((m) =>
    (m.alias + m.provider + m.model).toLowerCase().includes(q.toLowerCase()),
  );
  return (
    <>
      <PageHead>
        <button
          disabled={!!busy}
          onClick={() => job("Discovering", () => discover())}
        >
          <RefreshCw />
          Refresh
        </button>
      </PageHead>
      <p>
        Installed local models and eligible free hosted profiles. Switching
        starts a new session.
      </p>
      <Residency />
      <Filter q={q} edit={edit} what="models" />
      {filtered?.map((m) => (
        <div className="record model" key={m.id}>
          {m.provider === "ollama" ? <HardDrive /> : <Cloud />}
          <div>
            <strong>{m.alias}</strong>
            <small>
              {m.model} · {m.provider} · {number(m.context)} context
            </small>
            <small>
              Configured · {m.tools ? "tool calls" : "text tools"} ·{" "}
              {m.streaming ? "streaming" : "buffered"} ·{" "}
              {m.structured ? "structured" : "plain"} · {m.output} output
            </small>
            <Protocol model={m} />
          </div>
          <button
            disabled={!!busy || m.id === catalog?.preferred}
            onClick={() =>
              job("Saving", async () => {
                await rpc("default", { model: m.id });
                set({ catalog: { ...catalog!, preferred: m.id } });
              })
            }
          >
            {m.id === catalog?.preferred ? "Default" : "Make default"}
          </button>
          <button
            aria-label={"Use " + m.alias}
            disabled={!!busy}
            onClick={() => {
              if (selected !== m.id) {
                clearTask();
                set({ model: m.id, draft });
              }
              navigate("Workbench");
            }}
          >
            {selected === m.id ? <Check /> : "Use"}
          </button>
        </div>
      ))}
      {!filtered?.length && (
        <p>
          {q
            ? "No matching models."
            : "No eligible models. Start Ollama or connect a provider in Settings."}
        </p>
      )}
      <button className="mt-6" onClick={() => navigate("Settings")}>
        <KeyRound />
        Manage providers <ArrowRight />
      </button>
    </>
  );
}
function Settings() {
  const catalog = app((s) => s.catalog),
    home = app((s) => s.home),
    busy = app((s) => s.busy);
  const [provider, pick] = useState(""),
    [forget, remove] = useState(""),
    [health, update] = useState<Record<string, string>>({});
  return (
    <>
      <PageHead />
      <button className="record" onClick={() => navigate("Usage")}>
        <Activity />
        <div>
          <strong>Usage</strong>
          <small>Token totals by model and time range</small>
        </div>
        <ChevronRight />
      </button>
      <h3>API credentials</h3>
      <p>
        Environment keys load automatically. Using, saving or removing a stored
        key may open your desktop wallet.
      </p>
      {catalog?.providers.map((p) => (
        <div className="record" key={p.name}>
          <KeyRound />
          <div>
            <strong>{p.name}</strong>
            <small>
              {p.connected ? "Credential present" : "Disconnected"} ·{" "}
              {home?.providers[p.name]}
            </small>
          </div>
          {!p.connected && (
            <button
              disabled={!!busy}
              onClick={() =>
                job("Opening wallet", () =>
                  discover("unlock", { provider: p.name }),
                )
              }
            >
              Use saved key
            </button>
          )}
          {p.connected && (
            <button disabled={!!busy} onClick={() => remove(p.name)}>
              Forget
            </button>
          )}
          <button disabled={!!busy} onClick={() => pick(p.name)}>
            {p.connected ? "Replace" : "Connect"}
          </button>
        </div>
      ))}
      {Object.values(catalog?.notes || {}).map((n) => (
        <p key={n}>{n}</p>
      ))}
      <Resources key={home?.path} />
      <h3>Runtime policy</h3>
      <p>Effective values from the trusted Rivet configuration.</p>
      {Object.entries({ ...home?.policy, ...home?.limits }).map(
        ([key, value]) => (
          <div className="policy" key={key}>
            {key}
            <code>{String(value)}</code>
          </div>
        ),
      )}
      <h3>Diagnostics</h3>
      <button
        disabled={!!busy}
        onClick={() => job("Checking", async () => update(await rpc("doctor")))}
      >
        <Activity />
        Run environment checks
      </button>
      {Object.entries(health).map(([k, v]) => (
        <div className="policy" key={k}>
          {k}
          <code>{v}</code>
        </div>
      ))}
      {provider && (
        <Modal title={"Connect " + provider} close={() => pick("")}>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const form = new FormData(e.currentTarget);
              const key = String(form.get("key"));
              const save = form.has("save");
              pick("");
              job("Validating key", () =>
                discover("key", { provider, key, save }),
              );
            }}
          >
            <label>
              API key
              <input type="password" required autoComplete="off" name="key" />
            </label>
            <label className="save-key">
              <input name="save" type="checkbox" />
              Save in desktop wallet
            </label>
            <button className="primary">Connect</button>
          </form>
        </Modal>
      )}
      {forget && (
        <Modal title={"Forget " + forget + " key?"} close={() => remove("")}>
          <p>
            This deletes the saved credential. Shell exports are unaffected.
          </p>
          <button
            onClick={() => {
              remove("");
              job("Removing key", () =>
                discover("forget", { provider: forget }),
              );
            }}
          >
            Remove saved key
          </button>
        </Modal>
      )}
    </>
  );
}
function Files() {
  const path = app((s) => s.file);
  const [files, update] = useState<string[]>(),
    [q, edit] = useState(""),
    [content, write] = useState<string>(),
    [error, fail] = useState(""),
    [limit, more] = useState(100);
  useEffect(() => {
    let valid = true;
    rpc<string[]>("files")
      .then((r) => {
        if (valid) update(r.sort());
      })
      .catch(problem);
    return () => {
      valid = false;
    };
  }, []);
  useEffect(() => {
    let valid = true;
    write(undefined);
    fail("");
    if (path)
      rpc<string>("read", { path })
        .then((r) => {
          if (valid) write(r);
        })
        .catch((e) => {
          if (valid) fail(e.message);
        });
    return () => {
      valid = false;
    };
  }, [path]);
  const filtered = useMemo(
    () => files?.filter((p) => p.toLowerCase().includes(q.toLowerCase())),
    [files, q],
  );
  return (
    <div className={"browser " + (path ? "selected" : "")}>
      <div className="tree">
        <Filter q={q} edit={edit} what="files" />
        <div className="scroll">
          {!files
            ? "Loading…"
            : !filtered?.length
              ? "No matching files"
              : filtered.slice(0, limit).map((f) => (
                  <button
                    key={f}
                    title={f}
                    className="file"
                    aria-pressed={f === path}
                    onClick={() => set({ file: f })}
                  >
                    <FileCode2 />
                    {f}
                  </button>
                ))}
          {filtered && filtered.length > limit && (
            <button onClick={() => more(limit + 100)}>Show more</button>
          )}
        </div>
      </div>
      <div className="document">
        {path ? (
          <>
            <header>
              <button onClick={() => set({ file: "" })}>Files</button>
              <span className="truncate">{path}</span>
              {content !== undefined && <CopyText text={content} />}
            </header>
            {error ? (
              <p role="alert">{error}</p>
            ) : content == null ? (
              <p>Reading…</p>
            ) : (
              <Lines key={path} code text={content} />
            )}
          </>
        ) : (
          <p>Choose a file to inspect its contents.</p>
        )}
      </div>
    </div>
  );
}
function Changes() {
  const file = app((s) => s.file),
    home = app((s) => s.home);
  const [preview, review] = useState<{
    path: string;
    digest: string;
    diff: string;
  }>();
  const [diff, update] = useState<string>(),
    busy = app((s) => s.busy);
  return (
    <div className="document">
      <PageHead>
        {(["status", "staged", "unstaged"] as const).map((view) => (
          <button
            key={view}
            disabled={!!busy}
            onClick={() =>
              job("Inspecting Git", async () => {
                const result = await rpc<{
                  stdout: string;
                  stderr: string;
                  status: number;
                  truncated: boolean;
                }>("diff", { view });
                update(
                  (result.status
                    ? result.stderr
                    : result.stdout || "No changes.") +
                    (result.truncated ? "\n[Output truncated]" : ""),
                );
              })
            }
          >
            {view}
          </button>
        ))}
        <button
          disabled={!!busy}
          onClick={() =>
            job("Reading Git diff", async () => {
              const d = await rpc<{
                status: number;
                stdout: string;
                stderr: string;
                truncated: boolean;
              }>("diff");
              update(
                (d.status
                  ? d.stderr
                  : d.stdout || "No tracked changes against HEAD.") +
                  (d.truncated ? "\n[Output truncated]" : ""),
              );
            })
          }
        >
          <GitCompareIcon />
          Review Git diff
        </button>
      </PageHead>
      {file && !home?.read_only && (
        <button
          className="file"
          disabled={!!busy}
          onClick={() =>
            job("Preparing restore", async () =>
              review(await rpc("restore_preview", { path: file })),
            )
          }
        >
          Review restore from index · {file}
        </button>
      )}
      {preview && (
        <Modal title="Restore tracked file?" close={() => review(undefined)}>
          <p>
            This replaces unstaged edits in {preview.path} with the indexed
            version. The Git index stays unchanged.
          </p>
          <pre>{preview.diff}</pre>
          <button onClick={() => review(undefined)}>Cancel</button>
          <button
            className="remove-session"
            disabled={!!busy}
            onClick={() => {
              review(undefined);
              void job("Restoring", async () => {
                await rpc("restore_apply", {
                  path: preview.path,
                  digest: preview.digest,
                });
                update("Restored " + preview.path + " from the index.");
              });
            }}
          >
            Restore file
          </button>
        </Modal>
      )}
      {diff == null ? (
        <p>
          Inspect tracked changes against HEAD. Rivet will request permission
          before running Git. Untracked files are available in Files.
        </p>
      ) : (
        <Lines text={diff} />
      )}
    </div>
  );
}
import { GitCompare as GitCompareIcon } from "lucide-react";
export default function Pages({ page }: { page: Page }) {
  if (page === "Files") return <Files />;
  return (
    <div className="page">
      <div className="pagebody">
        {page === "Board" ? (
          <Board />
        ) : page === "Preview" ? (
          <Preview />
        ) : page === "Output" ? (
          <OutputPage />
        ) : page === "Skills" ? (
          <Skills />
        ) : page === "Settings" ? (
          <Settings />
        ) : page === "Usage" ? (
          <Usage />
        ) : page === "Sessions" ? (
          <Sessions />
        ) : page === "Changes" ? (
          <Changes />
        ) : (
          <Models />
        )}
      </div>
    </div>
  );
}
