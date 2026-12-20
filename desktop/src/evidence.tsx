import { useState } from "react";
import {
  app,
  job,
  rpc,
  refreshHome,
  type EventData,
  type Model,
} from "./runtime";
import { Modal } from "./primitives";
import { Picker } from "./interactions";

export function Protocol({ model }: { model: Model }) {
  const key = "rivet.protocol." + model.id;
  const [value, set] = useState(
    localStorage.getItem(key) || model.protocol || "json",
  );
  const busy = app((s) => s.busy);
  if (!model.protocol) return null;
  const role = /qwen2.5-coder:3b/i.test(model.model)
    ? "Coding baseline"
    : /gemma4:e2b/i.test(model.model)
      ? "General baseline"
      : /0\.[0-7]b|[3-7]\d\dm/i.test(model.model)
        ? "Short tasks"
        : "Local profile";
  return (
    <div className="protocol-choice">
      <small>{role}</small>
      <Picker
        label={"Tool protocol for " + model.alias}
        value={value}
        disabled={!!busy}
        options={[
          ["json", "Constrained JSON"],
          ["native", "Native tools · experimental"],
        ]}
        change={(v) => {
          localStorage.setItem(key, v);
          set(v);
        }}
      />
    </div>
  );
}

export function Recovery() {
  const home = app((s) => s.home),
    busy = app((s) => s.busy);
  const [view, show] = useState(false);
  const row = home?.pending?.[0];
  if (!home || !row) return null;
  function resolve(choice: string) {
    show(false);
    void job("Resolving write", async () => {
      await rpc("resolve_write", {
        workspace: home?.path,
        operation: row?.id,
        choice,
      });
      await refreshHome();
    });
  }
  return (
    <>
      <button
        className="recovery-warning"
        disabled={!!busy}
        onClick={() => show(true)}
      >
        Pending workspace write · Review {row.paths.length} files
      </button>
      {view && (
        <Modal title="Review pending write" close={() => show(false)}>
          <p>{home.path}</p>
          <pre>{row.paths.join("\n")}</pre>
          <p>
            Undo restores replaced files and removes newly created files. Rivet
            refuses to overwrite later changes. Keeping files discards the
            recovery copy.
          </p>
          <div className="flex gap-2">
            <button onClick={() => show(false)}>Later</button>
            <button disabled={!!busy} onClick={() => resolve("keep")}>
              Keep files
            </button>
            <button disabled={!!busy} onClick={() => resolve("undo")}>
              Undo write
            </button>
          </div>
        </Modal>
      )}
    </>
  );
}

export function Evidence({ events }: { events: EventData[] }) {
  const [diff, view] = useState<EventData>();
  const id = events.at(-1)?.trace_id;
  const run = id ? events.filter((e) => e.trace_id === id) : events;
  const models = run.filter((e) => e.model_call || e.failed_generation);
  const tools = run.filter((e) => e.tool);
  const sum = (rows: EventData[]) =>
    rows.reduce((n, e) => n + (e.seconds || 0), 0).toFixed(1);
  const reviews = events
    .filter((e) => e.review)
    .slice(-24)
    .reverse();
  const context = models.findLast(
    (e) => e.context_breakdown,
  )?.context_breakdown;
  return (
    <section className="run-summary">
      {models.length > 0 && (
        <>
          <h3>Run timing</h3>
          <dl>
            <dt>Model steps</dt>
            <dd>{models.length}</dd>
            <dt>Inference + waits</dt>
            <dd>{sum(models)}s</dd>
            <dt>Tools + approvals</dt>
            <dd>{sum(tools)}s</dd>
            <dt>Recovery subset</dt>
            <dd>{sum(models.filter((e) => e.recovery))}s</dd>
          </dl>
          {context && (
            <details>
              <summary>Latest input estimate</summary>
              {Object.entries(context).map(([key, v]) => (
                <div key={key}>
                  {key} · {v.toLocaleString()} tokens
                </div>
              ))}
            </details>
          )}
        </>
      )}
      {reviews.length > 0 && (
        <>
          <h3>Review writes</h3>
          {reviews.map((e, i) => (
            <button className="file" key={i} onClick={() => view(e)}>
              ± {e.target || e.tool} · #{e.operation}
            </button>
          ))}
        </>
      )}
      {diff && (
        <Modal title="Write preview" close={() => view(undefined)}>
          <p>{diff.target} · Recorded at write time</p>
          <pre className="review-lines">
            {diff.review?.split("\n").map((line, i) => (
              <span key={i} data-kind={line[0]}>
                {line}
                {"\n"}
              </span>
            ))}
          </pre>
        </Modal>
      )}
    </section>
  );
}
