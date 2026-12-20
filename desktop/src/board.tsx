import { useState, useEffect } from "react";
import {
  app,
  task,
  feed,
  loadSession,
  navigate,
  set,
  rpc,
  job,
  type Page,
} from "./runtime";
import { Lines } from "./primitives";
import {
  FileCode2,
  Columns2,
  PanelRightClose,
  PanelRightOpen,
} from "lucide-react";
import "./board.css";

export function Layouts() {
  function apply(width: number) {
    localStorage.setItem("rivet.inspector", String(width || 310));
    localStorage.setItem("rivet.layout", width ? "inspect" : "focus");
    set({ inspector: !!width, palette: false });
    navigate("Workbench");
    window.dispatchEvent(new Event("rivet-layout"));
  }
  return (
    <div className="layouts">
      <button onClick={() => apply(0)}>
        <PanelRightClose />
        Focus
      </button>
      <button onClick={() => apply(310)}>
        <PanelRightOpen />
        Standard
      </button>
      <button onClick={() => apply(480)}>
        <Columns2 />
        Review
      </button>
    </div>
  );
}

export function Board() {
  const home = app((s) => s.home),
    busy = app((s) => s.busy),
    events = task((s) => s.events),
    id = task((s) => s.id),
    status = task((s) => s.status),
    title = task((s) => s.messages[0]?.content),
    approval = app((s) => s.approval),
    waiting = feed((s) => s.wait),
    operation = feed((s) => s.operation);
  const current = status === "running" && !!busy;
  const sessions = (home?.sessions || []).filter(
    (s) => !current || s.id !== id,
  );
  const groups = ["Needs attention", "Verified", "Other runs"];
  function lane(state: string) {
    return [
      "waiting",
      "failed",
      "cancelled",
      "checks_failed",
      "blocked",
      "running",
    ].includes(state)
      ? 0
      : state === "checks_passed"
        ? 1
        : 2;
  }
  const roles = Array.from(
    new Set(events.map((e) => e.agent_id).filter(Boolean)),
  );
  return (
    <>
      <header className="pagehead">
        <h1>Run board</h1>
        <Layouts />
      </header>
      <p>
        {home?.path} · {home?.read_only ? "Read only" : "Workspace policy"} ·{" "}
        {sessions.length} saved
      </p>
      {current && (
        <button className="current-run" onClick={() => navigate("Workbench")}>
          <strong>
            {approval ? "Approval required" : waiting || operation || "Running"}
          </strong>
          {title}
        </button>
      )}
      <div className="lanes">
        {groups.map((label, index) => {
          const rows = sessions.filter((s) => lane(s.status) === index);
          return (
            <section key={label}>
              <h3>
                {label} · {rows.length}
              </h3>
              {rows.slice(0, 24).map((s) => (
                <button
                  key={s.id}
                  disabled={!!busy}
                  data-session-id={s.id}
                  onClick={() => loadSession(s.id)}
                >
                  <small>
                    {s.status === "running"
                      ? "Last saved while running"
                      : s.status.replaceAll("_", " ")}
                  </small>
                  <strong>{s.title}</strong>
                  <small>
                    {s.model} · {s.operations} operations
                  </small>
                </button>
              ))}
              {!rows.length && <p>No runs here</p>}
              {rows.length > 24 && (
                <button onClick={() => navigate("Sessions")}>
                  Browse all sessions
                </button>
              )}
            </section>
          );
        })}
      </div>
      {roles.length > 0 && (
        <>
          <h3>Agents in the open session</h3>
          {roles.map((k) => {
            const rows = events.filter((e) => e.agent_id === k);
            return (
              <details key={k}>
                <summary>
                  {rows.at(-1)?.role} · {k} · {rows.length} events
                </summary>
                {rows.slice(-15).map((r, i) => (
                  <p key={i}>
                    {r.tool || r.failure || r.routing || "Model step"}{" "}
                    {r.target} {r.ok === false ? "failed" : ""}
                  </p>
                ))}
              </details>
            );
          })}
        </>
      )}
    </>
  );
}

export function Panels({ page }: { page: Page }) {
  const root = app((s) => s.home?.path),
    file = app((s) => s.file);
  const key = "rivet.tabs." + root;
  const [paths, update] = useState<string[]>(() => {
    try {
      const a = JSON.parse(localStorage.getItem(key) || "[]");
      return Array.isArray(a)
        ? a.filter((x) => typeof x === "string").slice(-8)
        : [];
    } catch {
      return [];
    }
  });
  function save(a: string[]) {
    localStorage.setItem(key, JSON.stringify(a));
    update(a);
  }
  useEffect(() => {
    if (file && !paths.includes(file)) save([...paths, file].slice(-8));
  }, [file]);
  if (!["Files", "Changes", "Preview", "Output"].includes(page)) return null;
  return (
    <div className="panel-strip">
      {(["Files", "Changes", "Preview", "Output"] as const).map((p) => (
        <button
          key={p}
          aria-label={p + " panel"}
          aria-pressed={p === page}
          onClick={() => navigate(p)}
        >
          {p === "Output" ? "Terminal output" : p}
        </button>
      ))}
      {paths.map((p) => (
        <span key={p}>
          <button
            title={p}
            aria-pressed={p === file}
            onClick={() => {
              set({ file: p });
              navigate("Files");
            }}
          >
            <FileCode2 />
            {p.split("/").pop()}
          </button>
          <button
            aria-label={"Close " + p}
            onClick={() => {
              save(paths.filter((f) => f !== p));
              if (p === file) set({ file: "" });
            }}
          >
            ×
          </button>
        </span>
      ))}
    </div>
  );
}

export function OutputPage() {
  const text = feed((s) => s.output);
  return (
    <div className="document">
      <h1>Terminal output</h1>
      {text ? (
        <Lines text={text} follow />
      ) : (
        <p>No captured command output for this run.</p>
      )}
    </div>
  );
}

export function Preview() {
  const file = app((s) => s.file),
    busy = app((s) => s.busy);
  const [html, write] = useState(""),
    [checks, show] = useState<string[]>([]);
  useEffect(() => {
    write("");
    show([]);
  }, [file]);
  return (
    <>
      <header className="pagehead">
        <h1>Static preview</h1>
        <button
          disabled={!!busy || !file?.match(/\.html?$/i)}
          onClick={() =>
            job("Rendering preview", async () => {
              const source = await rpc<string>("read", { path: file });
              if (app.getState().file !== file) return;
              const template = document.createElement("template");
              template.innerHTML = source;
              const tree = template.content;
              show([
                "Page title " +
                  (tree.querySelector("title")?.textContent || "missing"),
                "Main headings " + tree.querySelectorAll("h1").length,
                "Images without alt " +
                  tree.querySelectorAll("img:not([alt])").length,
                "Buttons " + tree.querySelectorAll("button").length,
              ]);
              for (const node of tree.querySelectorAll("*")) {
                if (
                  !/^(HTML|HEAD|BODY|TITLE|STYLE|DIV|SPAN|P|A|SECTION|ARTICLE|MAIN|FOOTER|NAV|HEADER|ASIDE|STRONG|EM|H[1-6]|BUTTON|PRE|CODE|TABLE|TR|TH|TD|THEAD|TBODY|LI|UL|OL|HR|BR|SMALL|LABEL|INPUT)$/.test(
                    node.tagName,
                  )
                ) {
                  node.remove();
                  continue;
                }
                for (const a of Array.from(node.attributes))
                  if (
                    ![
                      "class",
                      "id",
                      "style",
                      "placeholder",
                      "type",
                      "value",
                    ].includes(a.name)
                  )
                    node.removeAttribute(a.name);
              }
              write(
                "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'\">" +
                  template.innerHTML,
              );
            })
          }
        >
          Preview HTML
        </button>
      </header>
      <p>
        {file || "Select an HTML document in Files."} · Scripts, forms,
        navigation and network access are disabled.
      </p>
      {html && (
        <>
          <p>{checks.join(" · ")}</p>
          <iframe
            className="static-preview"
            sandbox=""
            title="Isolated HTML preview"
            srcDoc={html}
          />
        </>
      )}
    </>
  );
}
