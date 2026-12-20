import { useState } from "react";
import { app, job, rpc, stop } from "./runtime";
type Server = {
  script: string;
  sha256?: string;
  version?: string;
  publisher?: string;
  tools: string[];
  resources: string[];
  enabled: boolean;
  auth_env?: string | null;
};
type Preferences = {
  isolate: boolean;
  workers: number;
  servers: Record<string, Server>;
};
type Info = {
  locked: boolean;
  preferences: Preferences;
  hardware: Record<string, number | string | null>;
  tools: {
    name: string;
    permission: string;
    description: string;
    schema: unknown;
  }[];
  skills: string[];
  notes: {
    id: number;
    body: string;
    kind: string;
    source: string;
    revision: number;
    valid: boolean;
    confirmed: boolean;
    confidence: number;
    expires: number | null;
  }[];
};
type Source = {
  path: string;
  symbols?: string[];
  imports?: (string | null)[];
  bytes: number;
};
export function Resources() {
  const [confirm, ask] = useState<number>();
  const [info, show] = useState<Info>(),
    [paths, list] = useState<Source[]>(),
    [query, search] = useState(""),
    busy = app((s) => !!s.busy);
  const [term, filter] = useState("");
  const [history, setHistory] = useState<Record<number, string>>({});
  const [draft, edit] = useState<{ id: number; body: string }>();
  const refresh = async (q = term) =>
    show(await rpc<Info>("resources", { query: q }));
  const [server, selectServer] = useState("");
  const [spec, configure] = useState<Server>({
    script: "",
    tools: [],
    resources: [],
    enabled: false,
  });
  const [inspection, inspect] = useState("");
  const save = (next: Preferences) =>
    job("Saving runtime settings", async () => {
      await rpc("runtime_preferences", { preferences: next });
      inspect("");
      await refresh();
    });

  return (
    <section className="resources">
      <h3>Runtime inspection</h3>
      <p>
        Directory-scoped commands use Bubblewrap. Other commands run on the host
        unless isolation is enabled.
      </p>
      <button
        disabled={busy}
        onClick={() => job("Inspecting", () => refresh())}
      >
        {info ? "Refresh resources" : "Inspect runtime"}
      </button>
      {info && (
        <>
          {Object.entries(info.hardware).map(([k, v]) => (
            <div className="policy" key={k}>
              <span>{k.replaceAll("_", " ")}</span>
              <code>{v ?? "Unavailable"}</code>
            </div>
          ))}
          <h3>Execution</h3>
          <label>
            <input
              type="checkbox"
              disabled={busy || info.locked}
              checked={info.preferences.isolate}
              onChange={(e) =>
                save({ ...info.preferences, isolate: e.target.checked })
              }
            />{" "}
            Isolate all commands with Bubblewrap
          </label>
          <p>
            Isolated commands can modify their mounted working directory.
            Network and home directories are unavailable.
          </p>
          <label>
            Parallel review workers{" "}
            <select
              disabled={busy}
              value={info.preferences.workers}
              onChange={(e) =>
                save({ ...info.preferences, workers: Number(e.target.value) })
              }
            >
              {[1, 2, 3, 4].map((n) => (
                <option key={n}>{n}</option>
              ))}
            </select>
          </label>
          <h3>Local MCP servers</h3>
          <p>
            Register a trusted Python script. Every connection needs approval.
            Leave allowlists empty for inspection only.
          </p>
          {Object.entries(info.preferences.servers).map(([name, item]) => (
            <div key={name}>
              <strong>{name}</strong> {item.version} · {item.publisher}{" "}
              <small title={item.sha256}>
                {item.sha256
                  ? "Pinned " + item.sha256.slice(0, 12)
                  : "Unpinned"}
              </small>{" "}
              · {item.enabled ? "Enabled" : "Disabled"}{" "}
              <button
                disabled={busy}
                onClick={() => {
                  selectServer(name);
                  configure(item);
                }}
              >
                Edit
              </button>
              <button
                disabled={busy}
                onClick={() =>
                  save({
                    ...info.preferences,
                    servers: {
                      ...info.preferences.servers,
                      [name]: { ...item, enabled: !item.enabled },
                    },
                  })
                }
              >
                {item.enabled ? "Disable" : "Enable"}
              </button>
              <button
                disabled={!item.enabled || busy}
                onClick={() =>
                  job("Inspecting server", async () =>
                    inspect(
                      await rpc<string>("inspect_server", { server: name }),
                    ),
                  )
                }
              >
                Inspect server
              </button>
            </div>
          ))}
          {inspection && <pre tabIndex={0}>{inspection}</pre>}
          <details>
            <summary>Register or edit server</summary>
            <label>
              Name
              <input
                value={server}
                onChange={(e) => selectServer(e.target.value)}
              />
            </label>
            <label>
              Absolute script path
              <input
                value={spec.script}
                onChange={(e) => configure({ ...spec, script: e.target.value })}
              />
            </label>
            {(["tools", "resources"] as const).map((k) => (
              <label key={k}>
                Allowed {k} (comma separated)
                <input
                  value={spec[k].join(",")}
                  onChange={(e) =>
                    configure({ ...spec, [k]: e.target.value.split(",") })
                  }
                />
              </label>
            ))}
            <button
              disabled={busy || !server || !spec.script}
              onClick={() =>
                save({
                  ...info.preferences,
                  servers: {
                    ...info.preferences.servers,
                    [server]: {
                      ...spec,
                      tools: spec.tools.map((x) => x.trim()).filter(Boolean),
                      resources: spec.resources
                        .map((x) => x.trim())
                        .filter(Boolean),
                      enabled: false,
                    },
                  },
                })
              }
            >
              Save disabled server
            </button>
          </details>
          <h3>Workspace memory</h3>
          <input
            aria-label="Search memory"
            placeholder="Find notes by topic or source"
            value={term}
            onChange={(e) => filter(e.target.value)}
          />
          <button
            disabled={busy}
            onClick={() => job("Searching notes", () => refresh())}
          >
            Search notes
          </button>
          {!info.notes.length && <p>No saved notes.</p>}
          {info.notes.map((n) => (
            <div key={n.id}>
              <small>
                {n.kind} ·{" "}
                {n.valid
                  ? n.confirmed
                    ? "confirmed"
                    : "unverified"
                  : "inactive"}{" "}
                · {n.source} · revision {n.revision} · confidence {n.confidence}
              </small>
              <p>{n.body}</p>
              {draft?.id === n.id ? (
                <textarea
                  aria-label="Edit memory"
                  value={draft.body}
                  onChange={(e) => edit({ id: n.id, body: e.target.value })}
                />
              ) : (
                <button onClick={() => edit({ id: n.id, body: n.body })}>
                  Edit note
                </button>
              )}
              {["Confirm note", "Invalidate"].map((action) => (
                <button
                  key={action}
                  disabled={busy}
                  onClick={() =>
                    job("Updating memory", async () => {
                      const valid = action === "Confirm note";
                      await rpc("revise_note", {
                        note: n.id,
                        revision: n.revision,
                        body: draft?.id === n.id ? draft.body : n.body,
                        valid,
                        confirmed: valid,
                      });
                      edit(undefined);
                      setHistory({});
                      await refresh();
                    })
                  }
                >
                  {action}
                </button>
              ))}
              <button
                disabled={busy}
                onClick={() =>
                  job("Reading revisions", async () =>
                    setHistory({
                      [n.id]: JSON.stringify(
                        await rpc("note_history", { note: n.id }),
                        null,
                        2,
                      ),
                    }),
                  )
                }
              >
                Revisions
              </button>
              {history[n.id] && <pre tabIndex={0}>{history[n.id]}</pre>}
              <button
                disabled={busy}
                onClick={() => {
                  if (confirm !== n.id) {
                    ask(n.id);
                    return;
                  }
                  job("Deleting note", async () => {
                    await rpc("forget_note", { note: n.id });
                    await refresh();
                  });
                }}
              >
                {confirm === n.id ? "Confirm deletion" : "Delete note"}
              </button>
            </div>
          ))}
          <h3>Workspace skills</h3>
          <p>
            {info.skills.join(", ") || "No skills found in skills/*/SKILL.md"}
          </p>
          <h3>Tool catalogue</h3>
          <p>
            Base runtime tools. Each task receives a subset and may add
            task-specific actions.
          </p>
          <input
            type="search"
            aria-label="Filter tools"
            placeholder="Find a tool or permission"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
          {info.tools
            .filter((t) =>
              (t.name + " " + t.permission + " " + t.description)
                .toLowerCase()
                .includes(query.toLowerCase()),
            )
            .map((t) => (
              <details key={t.name}>
                <summary>
                  {t.name} <small>{t.permission}</small>
                </summary>
                <p>{t.description}</p>
                <pre tabIndex={0}>{JSON.stringify(t.schema, null, 2)}</pre>
              </details>
            ))}
          <h3>Project map</h3>
          <button
            disabled={busy}
            onClick={() =>
              job("Mapping", async () => list(await rpc<Source[]>("map")))
            }
          >
            Inspect project map
          </button>
          {paths && (
            <p>
              {paths.length} entries · bounded scan · Python definitions and
              imports
            </p>
          )}
          {paths?.map((p) => (
            <details key={p.path}>
              <summary>{p.path}</summary>
              <p>{p.bytes} bytes</p>
              <code>{p.symbols?.join(", ")}</code>
              <p>{p.imports?.filter(Boolean).join(", ")}</p>
            </details>
          ))}
        </>
      )}
    </section>
  );
}
type Trial = {
  profile: string;
  recorded: number;
  trial: number;
  auto_batch: boolean;
  calls: number;
  seconds: number;
  success: boolean;
  tokens: number | null;
};
export function Trials() {
  const [rows, list] = useState<Trial[]>(),
    busy = app((s) => s.busy);
  const load = (profile?: string) =>
    job(profile ? "Benchmarking" : "Reading trials", async () =>
      list(await rpc<Trial[]>(profile ? "compare" : "trials", { profile })),
    );
  return (
    <section className="resources">
      <h3>Harness comparison</h3>
      <p>
        Four trials on localhost Ollama, alternating single and batched writes.
        Each trial checks two disposable files. No generated commands run. The
        selected model may load into memory.
      </p>
      <div className="flex flex-wrap gap-2">
        <button disabled={!!busy} onClick={() => load()}>
          Trial history
        </button>
        <button disabled={!!busy} onClick={() => load("smoke")}>
          Compare Qwen 0.6B
        </button>
        <button disabled={!!busy} onClick={() => load("lfm350")}>
          Compare LFM 350M
        </button>
        {busy === "Benchmarking" && (
          <button onClick={stop}>Stop comparison</button>
        )}
      </div>
      {rows?.length === 0 && <p>No trials recorded for this workspace.</p>}
      {rows?.map((r, i) => (
        <details key={r.recorded + "-" + i}>
          <summary>
            {r.profile} · {r.auto_batch ? "Batch" : "Single"} ·{" "}
            {r.success ? "Passed" : "Failed"} · {r.seconds}s
          </summary>
          <p>
            {new Date(r.recorded * 1000).toLocaleString()} · {r.calls} calls ·{" "}
            {r.tokens ?? "Unknown"} tokens
          </p>
          <pre tabIndex={0}>{JSON.stringify(r, null, 2)}</pre>
        </details>
      ))}
    </section>
  );
}
export function Residency() {
  const [rows, list] = useState<Record<string, number | null>>(),
    busy = app((s) => s.busy);
  return (
    <section className="resources">
      <button
        disabled={!!busy}
        onClick={() =>
          job("Checking residency", async () =>
            list(await rpc<Record<string, number | null>>("residency")),
          )
        }
      >
        Check Ollama residency
      </button>
      {rows && Object.keys(rows).length === 0 && (
        <p>No resident models reported.</p>
      )}
      {rows &&
        Object.entries(rows).map(([name, size]) => (
          <p key={name}>
            {name} ·{" "}
            {size === null
              ? "VRAM unavailable"
              : Math.round(size / 1048576) + " MiB VRAM"}
          </p>
        ))}
    </section>
  );
}
