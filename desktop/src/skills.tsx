import { useEffect, useState } from "react";
import { Upload, Search, Workflow, FileText } from "lucide-react";
import { app, rpc, job } from "./runtime";
import "./skills.css";

type Skill = {
  name: string;
  trigger: string;
  body: string;
  group: string;
  enabled: boolean;
  turns: number;
  ok: number;
  failed: number;
  tokens: number;
};
export function Skills() {
  const root = app((s) => s.home?.path),
    busy = app((s) => s.busy);
  const [rows, update] = useState<Skill[]>(),
    [error, fail] = useState(""),
    [selected, pick] = useState(""),
    [query, filter] = useState(""),
    [adding, show] = useState(false);
  useEffect(() => {
    let stale = false;
    update(undefined);
    fail("");
    show(false);
    pick("");
    rpc<Skill[]>("skills")
      .then((r) => {
        if (!stale) update(r);
      })
      .catch((e) => {
        if (!stale) fail(String(e));
      });
    return () => {
      stale = true;
    };
  }, [root]);
  const list =
    rows?.filter((s) =>
      [s.name, s.trigger, s.group]
        .join(" ")
        .toLowerCase()
        .includes(query.trim().toLowerCase()),
    ) ?? [];
  const current = list.find((s) => s.name === selected) ?? list[0];
  return (
    <>
      <header className="pagehead">
        <h1>Skills</h1>
        <button
          disabled={!!busy || !rows}
          aria-expanded={adding}
          onClick={() => show(!adding)}
        >
          <Upload />
          Import skill
        </button>
      </header>
      {adding && (
        <form
          className="skill-import"
          onSubmit={(e) => {
            e.preventDefault();
            const data = new FormData(e.currentTarget);
            void job("Import skill", async () => {
              const file = data.get("file") as File;
              if (file.size > 8192 || !file.name.toLowerCase().endsWith(".md"))
                throw Error("Select a Markdown file up to 8 KiB.");
              const name = String(data.get("name"));
              update(
                await rpc<Skill[]>("import_skill", {
                  name,
                  body: await file.text(),
                }),
              );
              filter("");
              pick(name);
              show(false);
            });
          }}
        >
          <p>
            Import Markdown for this workspace. Only the first 1,200 characters
            are included when invoked. Scripts are never loaded.
          </p>
          <input
            name="name"
            aria-label="Skill name"
            required
            pattern="[a-z0-9][a-z0-9_\-]{0,59}"
            placeholder="skill-name"
            maxLength={60}
          />
          <input
            name="file"
            type="file"
            aria-label="Skill file"
            accept=".md"
            required
          />
          <button disabled={!!busy}>Save skill</button>
        </form>
      )}
      {error ? (
        <p role="alert">{error}</p>
      ) : !rows ? (
        <p role="status">Loading workspace skills…</p>
      ) : (
        <>
          <div className="skill-search">
            <Search />
            <input
              type="search"
              aria-label="Search skills"
              placeholder="Search by name or trigger"
              value={query}
              onChange={(e) => filter(e.target.value)}
            />
            <span>
              {rows.filter((s) => s.enabled).length} / {rows.length} enabled
            </span>
          </div>
          {!current ? (
            <p>No skills match your search.</p>
          ) : (
            <div className="skill-grid">
              <div>
                {list.map((row, i) => (
                  <div key={row.name}>
                    {row.group !== list[i - 1]?.group && <h3>{row.group}</h3>}
                    <button
                      className="skill-row"
                      aria-pressed={row === current}
                      onClick={() => pick(row.name)}
                    >
                      {row.group === "Imported" ? <FileText /> : <Workflow />}
                      {row.name}
                      <span>{row.enabled ? "On" : "Off"}</span>
                    </button>
                  </div>
                ))}
              </div>
              <section className="skill-inspector">
                <div className="skill-heading">
                  <h2>{current.name}</h2>
                  <button
                    role="switch"
                    aria-checked={current.enabled}
                    aria-label={"Enable " + current.name}
                    disabled={!!busy}
                    onClick={() =>
                      void job("Save skill", async () =>
                        update(
                          await rpc<Skill[]>("toggle_skill", {
                            name: current.name,
                            enabled: !current.enabled,
                          }),
                        ),
                      )
                    }
                  >
                    <i />
                    {current.enabled ? "Enabled" : "Disabled"}
                  </button>
                </div>
                <p>{current.trigger}</p>
                <h3>
                  {current.group === "Imported"
                    ? "Untrusted reference"
                    : "Instructions"}
                </h3>
                <pre>{current.body}</pre>
                <h3>Last 50 sessions</h3>
                <dl>
                  {[
                    ["Steps", current.turns],
                    ["Tokens", current.tokens],
                    ["Tools passed", current.ok],
                    ["Tools failed", current.failed],
                  ].map(([label, value]) => (
                    <div key={label}>
                      <dt>{label}</dt>
                      <dd>{value.toLocaleString()}</dd>
                    </div>
                  ))}
                </dl>
                <p>
                  Steps can use several skills. Counts overlap across skills.
                </p>
                <p>
                  Changes apply to the next task in this workspace. Tool
                  permissions and required checks stay in force.
                </p>
              </section>
            </div>
          )}
        </>
      )}
    </>
  );
}
