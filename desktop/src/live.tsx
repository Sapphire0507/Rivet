import { useEffect, useState } from "react";
import {
  ChevronRight,
  Check,
  CircleAlert,
  Terminal,
  FilePenLine,
  BookOpen,
  ListChecks,
  Wrench,
} from "lucide-react";
import { app, task, feed, type EventData } from "./runtime";
import "./live.css";

const verbs: Record<string, [string, string]> = {
  plan_implementation: ["Planning changes", "Planned changes"],
  update_plan: ["Updating checklist", "Updated checklist"],
  batch_write: ["Writing files", "Wrote files"],
  batch_edit: ["Editing files", "Edited files"],
  write_file: ["Writing", "Wrote"],
  edit_file: ["Editing", "Edited"],
  read_file: ["Reading", "Read"],
  read_file_range: ["Reading", "Read"],
  run_command: ["Running", "Ran"],
  list_files: ["Exploring", "Explored"],
  delete_file: ["Deleting", "Deleted"],
  web_search: ["Searching the web", "Searched the web"],
};
function label(name: string, done = false) {
  return verbs[name]?.[done ? 1 : 0] ?? name.replaceAll("_", " ");
}
function icon(name: string) {
  return name === "run_command"
    ? Terminal
    : /write|edit|delete/.test(name)
      ? FilePenLine
      : /read|list/.test(name)
        ? BookOpen
        : /plan/.test(name)
          ? ListChecks
          : Wrench;
}
function Clock() {
  const [start] = useState(Date.now);
  const [seconds, tick] = useState(0);
  useEffect(() => {
    const timer = setInterval(
      () => tick(Math.floor((Date.now() - start) / 1000)),
      1000,
    );
    return () => clearInterval(timer);
  }, [start]);
  return (
    <time>
      {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, "0")}
    </time>
  );
}
function Live({ latest }: { latest?: EventData }) {
  const op = feed((s) => s.operation),
    wait = feed((s) => s.wait),
    streaming = feed((s) => !!s.chunk),
    approval = app((s) => !!s.approval);
  const target = latest?.request === op ? latest.target : "";
  const phase = approval
    ? "Waiting for approval"
    : wait ||
      (op
        ? label(op)
        : streaming
          ? "Responding"
          : latest?.ok === false
            ? "Reviewing failure"
            : "Thinking");
  const Icon = icon(op);
  return (
    <div className="live-line" data-paused={!!wait || approval}>
      <span className="live-core" aria-hidden>
        <i />
        <i />
        <i />
      </span>
      <span role="status" className="live-label" key={phase}>
        {op && <Icon />}
        {phase}
        {target && <code>{target}</code>}
      </span>
      <Clock />
    </div>
  );
}
const grouped = new WeakMap<EventData[], Map<number, EventData[]>>();
const emptyRows: EventData[] = [];
function steps(events: EventData[], turn: number) {
  let index = grouped.get(events);
  if (!index) {
    index = new Map();
    for (const e of events) {
      if (e.turn === undefined || !e.tool) continue;
      if (!index.has(e.turn)) index.set(e.turn, []);
      index.get(e.turn)!.push(e);
    }
    grouped.set(events, index);
  }
  return index.get(turn) ?? emptyRows;
}
export function WorkLog({ turn, last }: { turn: number; last: boolean }) {
  const rows = task((s) => steps(s.events, turn)),
    latest = task((s) =>
      last ? s.events.findLast((e) => !!e.request) : undefined,
    ),
    status = task((s) => s.status);
  const running = last && status === "running";

  const [expanded, expand] = useState<boolean>();
  const open = expanded ?? running;
  const shown = open ? rows.slice(-80) : [];
  const failed = rows.filter((e) => e.ok === false).length;
  if (!running && !rows.length && !(last && status === "failed")) return null;
  return (
    <section className="work-log" aria-label="Agent activity">
      {rows.length > 0 && (
        <>
          <button
            className="log-toggle"
            aria-expanded={open}
            onClick={() => expand(!open)}
          >
            <ChevronRight />
            {rows.length} {rows.length === 1 ? "step" : "steps"}
            {failed > 0 && <span> · {failed} failed</span>}
          </button>
          {open && (
            <div className="log-list">
              {rows.length > 80 && <small>Latest 80 steps</small>}
              {shown.map((e, i) => {
                const Icon = icon(e.tool!);
                return (
                  <div
                    className="log-item"
                    data-failed={e.ok === false}
                    key={rows.length - shown.length + i}
                  >
                    <Icon />
                    <span>
                      {e.ok === false
                        ? e.tool!.replaceAll("_", " ")
                        : label(e.tool!, true)}{" "}
                      {e.target && <code>{e.target}</code>}
                    </span>
                    <time>{e.seconds?.toFixed(1)}s</time>
                    {e.ok === false ? (
                      <CircleAlert aria-label="Failed" />
                    ) : (
                      <Check aria-label="Completed" />
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </>
      )}
      {running && <Live latest={latest} />}
      {last && status === "failed" && (
        <p role="alert">Run failed. Open Activity for details.</p>
      )}
    </section>
  );
}
