import { Evidence } from "./evidence";
import { Fragment } from "react";
import { WorkLog } from "./live";
import { Agent, Picker } from "./interactions";
import { memo, useState, useRef, useEffect } from "react";
import {
  ArrowUp,
  ArrowDown,
  ArrowUpRight,
  Bot,
  Brain,
  Check,
  ChevronRight,
  Circle,
  CircleAlert,
  FileCode2,
  GitCompare,
  Layers,
  MessageSquare,
  PanelRight,
  ScanSearch,
  Square,
  SquareTerminal,
  X,
  ClipboardList,
  Activity,
} from "lucide-react";
import {
  app,
  set,
  task,
  feed,
  navigate,
  run,
  stop,
  clearTask,
  revoke,
  type EventData,
} from "./runtime";
import { CopyText, Drawing, Lines } from "./primitives";

function Start() {
  const project = app((s) => s.home?.path.split("/").pop());
  return (
    <div className="start">
      <div className="blueprint">
        <div>
          <small>LOCAL WORKSPACE</small>
          <h1>{project || "New task"}</h1>
          <p>
            Plan a change, inspect the codebase <br />
            or verify your work.
          </p>
        </div>
        <Drawing />
      </div>
      <h3>Quick start</h3>
      {[
        {
          icon: ScanSearch,
          title: "Explore the project",
          subtitle: "Map the architecture and entry points",
          prompt:
            "Inspect this project and explain its architecture and entry points. Cite the relevant files. Do not change files.",
        },
        {
          icon: GitCompare,
          title: "Review changes",
          subtitle: "Inspect the current Git diff",
          prompt: "",
        },
        {
          icon: SquareTerminal,
          title: "Run tests",
          subtitle: "Find and run the project’s test suite",
          prompt:
            "Identify the test command and run the existing test suite with verify=true. Report failures and their likely causes. Do not edit files.",
        },
      ].map(({ icon: Icon, title, subtitle, prompt }) => (
        <button
          className="shortcut"
          key={title}
          onClick={() => {
            if (!prompt) return navigate("Changes");
            set({ draft: prompt, mode: "run" });
            document.querySelector("textarea")?.focus();
          }}
        >
          <Icon />
          <span>
            {title}
            <small>{subtitle}</small>
          </span>
          <ArrowUpRight />
        </button>
      ))}
    </div>
  );
}
const Message = memo(function Message({
  role,
  content,
}: {
  role: string;
  content: string;
}) {
  return (
    <article className={role === "user" ? "message mine" : "message reply"}>
      <header>
        <strong>{role === "user" ? "You" : "Rivet"}</strong>
        <CopyText text={content} />
      </header>
      {content
        .split("```")
        .map((part, i) =>
          i % 2 ? <pre key={i}>{part}</pre> : <div key={i}>{part}</div>,
        )}
    </article>
  );
});
function Streaming() {
  const text = feed((s) => s.chunk);
  return text ? (
    <article className="message reply stream">
      <header>
        <strong>Rivet</strong>
      </header>
      {text}
    </article>
  ) : null;
}
function followPointer(event: React.PointerEvent<HTMLDivElement>) {
  const layer = event.currentTarget.lastElementChild as HTMLElement;
  if (
    event.pointerType !== "mouse" ||
    !layer.classList.contains("pointer-light")
  )
    return;
  const rect = event.currentTarget.getBoundingClientRect();
  layer.style.setProperty(
    "--spot",
    "translate3d(" +
      (event.clientX - rect.left - 70) +
      "px," +
      (event.clientY - rect.top - 70) +
      "px,0)",
  );
}
function Transcript() {
  const messages = task((s) => s.messages),
    status = task((s) => s.status);
  let turn = -1;
  const lastTurn = messages.filter((m) => m.role === "user").length - 1;
  const area = useRef<HTMLDivElement>(null),
    stick = useRef(true);
  const [away, mark] = useState(false);
  useEffect(() => {
    const el = area.current!;
    const ro = new ResizeObserver(() => {
      if (stick.current) el.scrollTop = el.scrollHeight;
    });
    ro.observe(el.firstElementChild!);
    return () => ro.disconnect();
  }, []);
  return (
    <div className="thread-shell" onPointerMove={followPointer}>
      <div
        className="thread"
        ref={area}
        onScroll={(e) => {
          const el = e.currentTarget;
          stick.current = el.scrollHeight - el.scrollTop - el.clientHeight < 64;
          mark(!stick.current);
        }}
      >
        <div className="flow">
          {messages.length ? (
            <>
              {messages.map((m, i) => (
                <Fragment key={i}>
                  <Message {...m} />
                  {m.role === "user" && (
                    <WorkLog turn={++turn} last={turn === lastTurn} />
                  )}
                </Fragment>
              ))}
              <Streaming />
              {status !== "running" && (
                <div className="stamp">{status.replaceAll("_", " ")}</div>
              )}
            </>
          ) : (
            <Start />
          )}
        </div>
        {away && (
          <button
            className="latest"
            onClick={() => {
              area.current!.scrollTop = area.current!.scrollHeight;
            }}
          >
            <ArrowDown /> Latest
          </button>
        )}
      </div>
      <div className="pointer-light" aria-hidden />
    </div>
  );
}
function Composer() {
  const draft = app((s) => s.draft),
    mode = app((s) => s.mode),
    busy = app((s) => s.busy),
    catalog = app((s) => s.catalog),
    current = app((s) => s.model);
  const id = task((s) => s.id),
    wait = feed((s) => s.wait),
    operation = feed((s) => s.operation);
  const question = task((s) => s.question);
  const automatic = app((s) => s.automatic);
  const reasoning = app((s) => s.reasoning);
  const control = catalog?.models.find((m) => m.id === current)?.reasoning;
  const level = !control
    ? "N/A"
    : reasoning
      ? "On"
      : control === "effort"
        ? "Low"
        : "Off";
  const active = busy === "Running" || busy === "Streaming";
  return (
    <div className="compose-wrap">
      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault();
          run();
        }}
      >
        {active && (
          <div role="status" className="running">
            <span />
            {wait || operation || busy + "…"}
            {automatic && (
              <button type="button" className="ml-auto" onClick={revoke}>
                Auto-approving edits · Stop
              </button>
            )}
          </div>
        )}
        {question && !active && (
          <p role="status">
            Waiting for clarification. Reply here to resume this task.
          </p>
        )}
        <textarea
          value={draft}
          aria-label="Task prompt"
          rows={3}
          placeholder={
            mode === "ask"
              ? "Ask a question without tools…"
              : "Describe a task for Rivet…"
          }
          onChange={(e) => set({ draft: e.target.value })}
          onKeyDown={(e) => {
            if (
              e.key === "Enter" &&
              !e.shiftKey &&
              !e.nativeEvent.isComposing
            ) {
              e.preventDefault();
              run();
            }
          }}
        />
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={!!busy || !!id}
            title={
              id
                ? "New session to change mode"
                : "Toggle agent or text-only mode"
            }
            onClick={() => set({ mode: mode === "run" ? "ask" : "run" })}
          >
            {mode === "run" ? (
              <>
                <Bot />
                Agent
              </>
            ) : (
              <>
                <MessageSquare />
                Ask
              </>
            )}
          </button>
          <Picker
            label="Active model"
            value={current}
            disabled={!!busy || !!id}
            change={(model) => set({ model })}
            options={catalog?.models.map((m) => [m.id, m.model]) || []}
          />

          <button
            type="button"
            className="reasoning"
            aria-label="Reasoning"
            aria-pressed={!!control && reasoning}
            disabled={!!busy || !control}
            title={
              !control
                ? "Reasoning control unavailable for this model"
                : control === "effort"
                  ? "GPT-OSS supports low or medium effort"
                  : "Turn reasoning off for faster replies or on for deeper analysis"
            }
            onClick={() => {
              localStorage.setItem("rivet.reasoning", reasoning ? "off" : "on");
              set({ reasoning: !reasoning });
            }}
          >
            <Brain />
            <span>Reasoning</span>
            {level}
          </button>
          {active ? (
            <button
              type="button"
              onClick={stop}
              className="primary ml-auto"
              aria-label="Stop generation"
            >
              <Square /> Stop
            </button>
          ) : (
            <button
              aria-label="Send task"
              className="send primary ml-auto"
              disabled={!draft.trim() || !!busy}
            >
              <ArrowUp />
            </button>
          )}
        </div>
      </form>
    </div>
  );
}
function Trace({ events }: { events: EventData[] }) {
  const [filter, change] = useState("");
  const assessment = task((s) => s.assessment);
  const summary = task((s) => s.summary);
  const latest = [...events].reverse().find((e) => e.context_limit);
  const rows = events
    .filter(
      (e) =>
        !filter ||
        [
          e.role,
          e.agent_id,
          e.tool,
          e.routing,
          e.failure,
          e.error,
          e.ok === false ? "failed" : "",
          e.at ? new Date(e.at * 1000).toLocaleTimeString() : "",
        ]
          .join(" ")
          .toLowerCase()
          .includes(filter.toLowerCase()),
    )
    .filter(
      (e) =>
        e.routing ||
        e.tool ||
        e.iteration ||
        e.error ||
        e.failure ||
        e.missing_evidence ||
        e.remaining,
    );
  const longest = Math.max(0.001, ...rows.map((e) => e.seconds || 0));
  return (
    <div className="trace">
      <Evidence events={events} />
      {assessment && <p>Assessment · {assessment}</p>}
      {latest && (
        <details className="budget">
          <summary>
            Context ·{" "}
            {latest.usage?.prompt_tokens ?? latest.estimated_input_tokens} /{" "}
            {latest.context_limit}
          </summary>
          <p>
            Estimated input {latest.estimated_input_tokens} · Reported input{" "}
            {latest.usage?.prompt_tokens ?? "unavailable"} · Output reserve{" "}
            {latest.output_reserve}
          </p>
          <p>Offered tools · {latest.available_tools?.join(", ") || "None"}</p>
          {summary && <pre tabIndex={0}>{summary}</pre>}
        </details>
      )}
      <input
        aria-label="Filter activity"
        type="search"
        placeholder="Tool, agent, failure or time"
        value={filter}
        onChange={(e) => change(e.target.value)}
      />
      {!rows.length ? (
        <p>Calls, retries and tool results will appear here.</p>
      ) : (
        <h3>
          Run timeline <span>{rows.length} events</span>
        </h3>
      )}
      {rows.length > 80 && <p>Showing the last 80 matching events.</p>}
      {rows.slice(-80).map((e, i) => (
        <details key={i} className={e.error || e.ok === false ? "bad" : ""}>
          <summary>
            <i />
            {e.routing ||
              e.failure ||
              e.tool ||
              e.error ||
              e.missing_evidence ||
              (e.remaining
                ? "Retry · " + e.remaining + "s"
                : "Model · " + e.iteration)}
            <small>
              {e.protocol ? e.protocol + " · " : ""}
              {e.seconds?.toFixed(2)}
              {e.seconds != null ? "s " : ""}
              {e.tool
                ? e.ok
                  ? "✓"
                  : "failed"
                : e.usage?.total_tokens
                  ? e.usage.total_tokens.toLocaleString() + " tokens"
                  : ""}
            </small>
            {e.iteration != null && !e.tool && e.skills?.length ? (
              <small className="skill-trace">{e.skills.join(" · ")}</small>
            ) : null}
            {e.seconds != null && (
              <div className="duration" aria-hidden>
                <b style={{ width: (100 * e.seconds) / longest + "%" }} />
              </div>
            )}
          </summary>
          <dl>
            {Object.entries(e)
              .filter(([k]) => k !== "seconds")
              .map(([k, v]) => (
                <div key={k}>
                  <dt>{k.replaceAll("_", " ")}</dt>
                  <dd>
                    {typeof v === "object"
                      ? JSON.stringify(v, null, 2)
                      : String(v)}
                  </dd>
                </div>
              ))}
          </dl>
        </details>
      ))}
    </div>
  );
}
function Inspector() {
  const [width, resize] = useState(
    () => Number(localStorage.getItem("rivet.inspector")) || 310,
  );
  function adjust(value: number) {
    const next = Math.min(560, Math.max(270, Math.round(value)));
    resize(next);
    localStorage.setItem("rivet.inspector", String(next));
  }
  useEffect(() => {
    const load = () =>
      resize(Number(localStorage.getItem("rivet.inspector")) || 310);
    window.addEventListener("rivet-layout", load);
    return () => window.removeEventListener("rivet-layout", load);
  }, []);
  const [tab, select] = useState("Plan");
  const todos = task((s) => s.todos),
    approach = task((s) => s.approach),
    events = task((s) => s.events),
    files = task((s) => s.changed),
    checks = task((s) => s.checks);
  return (
    <aside
      className="inspector"
      style={{ "--pane": width + "px" } as React.CSSProperties}
    >
      <div
        className="pane-grip"
        role="separator"
        aria-label="Inspector width"
        aria-orientation="vertical"
        tabIndex={0}
        aria-valuemin={270}
        aria-valuemax={560}
        aria-valuenow={width}
        onKeyDown={(e) => {
          if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
            e.preventDefault();
            adjust(width + (e.key === "ArrowLeft" ? 20 : -20));
          }
        }}
        onDoubleClick={() => adjust(310)}
        onPointerDown={(e) => e.currentTarget.setPointerCapture(e.pointerId)}
        onPointerMove={(e) => {
          if (e.currentTarget.hasPointerCapture(e.pointerId))
            adjust(
              e.currentTarget.parentElement!.getBoundingClientRect().right -
                e.clientX,
            );
        }}
      />
      <header>
        {["Plan", "Activity"].map((t) => (
          <button key={t} aria-pressed={tab === t} onClick={() => select(t)}>
            {t === "Plan" ? <ClipboardList /> : <Activity />}
            {t}
          </button>
        ))}
        <button
          aria-label="Close inspector"
          className="ml-auto"
          onClick={() => set({ inspector: false })}
        >
          <X />
        </button>
      </header>
      <div className="scroll">
        {tab === "Activity" ? (
          <Trace events={events} />
        ) : (
          <>
            <h3>Implementation</h3>
            {approach ? (
              <p>{approach}</p>
            ) : (
              <div className="placeholder">
                <Layers />
                <strong>Awaiting task</strong>
                <p>
                  The implementation plan appears here when a coding task
                  begins.
                </p>
              </div>
            )}
            <h3>
              To-do{" "}
              <span>
                {todos.filter((t) => t.status === "done").length} /{" "}
                {todos.length}
              </span>
            </h3>
            {!todos.length && <p>No steps yet</p>}
            {todos.map((t, i) => (
              <div key={i} className={"step " + t.status}>
                {t.status === "done" ? (
                  <Check />
                ) : t.status === "blocked" ? (
                  <CircleAlert />
                ) : t.status === "active" ? (
                  <ChevronRight />
                ) : (
                  <Circle />
                )}
                <div>
                  <b>{t.path}</b>
                  {t.action}
                </div>
              </div>
            ))}
            <h3>
              Changed files <span>{files.length}</span>
            </h3>
            {!files.length && <p>No file changes recorded</p>}
            {files.map((path) => (
              <button
                className="file"
                key={path}
                onClick={() => {
                  set({ file: path });
                  navigate("Files");
                }}
              >
                <FileCode2 />
                {path}
              </button>
            ))}
            {checks.length > 0 && (
              <>
                <h3>Verification</h3>
                {checks.map((c, i) => (
                  <p key={i}>
                    {c.program} {c.args.join(" ")} ·{" "}
                    {c.stale
                      ? "outdated"
                      : c.timeout
                        ? "timeout"
                        : "exit " + c.status}
                  </p>
                ))}
              </>
            )}
          </>
        )}
      </div>
    </aside>
  );
}
function Output() {
  const text = feed((s) => s.output);
  return (
    <section className="output">
      <header>
        <SquareTerminal /> Command output{" "}
        <button
          className="ml-auto"
          onClick={() => set({ output: false })}
          aria-label="Close output"
        >
          <X />
        </button>
      </header>
      {text ? (
        <Lines follow text={text} />
      ) : (
        <p>Output from approved commands appears here.</p>
      )}
    </section>
  );
}
export function Workbench() {
  const inspector = app((s) => s.inspector),
    output = app((s) => s.output),
    busy = app((s) => s.busy);
  const title = task((s) => s.messages[0]?.content);
  return (
    <div className="bench">
      <div className="stage">
        <header className="stagebar">
          <Agent />
          <span className="truncate">{title || "New task"}</span>
          <button
            className="ml-auto"
            aria-pressed={output}
            title="Command output"
            aria-label="Command output"
            onClick={() => set({ output: !output })}
          >
            <SquareTerminal />
          </button>
          <button
            aria-pressed={inspector}
            aria-label="Toggle inspector"
            title="Inspector"
            onClick={() => set({ inspector: !inspector })}
          >
            <PanelRight />
          </button>
          <button
            title="New task"
            aria-label="Close task"
            disabled={!!busy}
            onClick={clearTask}
          >
            <X />
          </button>
        </header>
        <Transcript />
        <Composer />
        {output && <Output />}
      </div>
      {inspector && <Inspector />}
    </div>
  );
}
