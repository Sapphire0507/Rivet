import { branchSession } from "./runtime";
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { Check, ChevronDown, Sun, Moon } from "lucide-react";
import { Modal } from "./primitives";
import {
  deleteSession,
  loadSession,
  app,
  feed,
  task,
  navigate,
  set,
  clearTask,
} from "./runtime";

type Item = { label: string; action: () => void; checked?: boolean };
type Anchor = { x: number; y: number; top: number; width: number };
function Popup({
  items,
  anchor,
  label,
  close,
}: {
  items: Item[];
  anchor: Anchor;
  label: string;
  close: () => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const old = document.activeElement;
    const el = ref.current!;
    const rect = el.getBoundingClientRect();
    el.style.left =
      Math.max(6, Math.min(anchor.x, innerWidth - rect.width - 6)) + "px";
    el.style.top =
      Math.max(
        6,
        Math.min(
          innerHeight - rect.height - 6,
          anchor.y + rect.height > innerHeight && anchor.top > rect.height
            ? anchor.top - 5
            : anchor.y,
        ),
      ) + "px";
    (
      el.querySelector<HTMLElement>("[aria-checked=true]") ??
      el.querySelector<HTMLElement>("button")
    )?.focus();
    const outside = (e: PointerEvent) => {
      if (!el.contains(e.target as Node)) close();
    };
    window.addEventListener("pointerdown", outside, true);
    window.addEventListener("resize", close);
    return () => {
      window.removeEventListener("pointerdown", outside, true);
      window.removeEventListener("resize", close);
      if (old instanceof HTMLElement) old.focus({ preventScroll: true });
    };
  }, []);
  return createPortal(
    <div
      ref={ref}
      className="popup"
      role="menu"
      aria-label={label}
      style={{
        minWidth: Math.min(innerWidth - 12, Math.max(210, anchor.width)),
      }}
      onKeyDown={(e) => {
        e.stopPropagation();
        if (e.key === "Escape" || e.key === "Tab") {
          close();
          return;
        }
        const buttons = Array.from(ref.current!.querySelectorAll("button"));
        const i = buttons.indexOf(document.activeElement as HTMLButtonElement);
        const next: Record<string, number> = {
          Home: 0,
          End: buttons.length - 1,
          ArrowUp: (i + buttons.length - 1) % buttons.length,
          ArrowDown: (i + 1) % buttons.length,
        };
        if (e.key in next) {
          e.preventDefault();
          buttons[next[e.key]].focus();
        }
      }}
    >
      {items.map((item, i) => (
        <button
          key={i}
          type="button"
          role={item.checked === undefined ? "menuitem" : "menuitemradio"}
          aria-checked={item.checked}
          onClick={() => {
            close();
            item.action();
          }}
        >
          {item.label}
          {item.checked && <Check className="ml-auto" />}
        </button>
      ))}
    </div>,
    document.body,
  );
}
export function Picker({
  label,
  value,
  options,
  change,
  disabled,
}: {
  label: string;
  value: string;
  options: [string, string][];
  change: (id: string) => void;
  disabled?: boolean;
}) {
  const [pos, open] = useState<Anchor>();
  return (
    <>
      <button
        className="picker"
        type="button"
        aria-label={label}
        disabled={disabled || !options.length}
        aria-haspopup="menu"
        aria-expanded={!!pos}
        onClick={(e) => {
          const r = e.currentTarget.getBoundingClientRect();
          open({ x: r.left, y: r.bottom + 5, top: r.top, width: r.width });
        }}
      >
        <span className="truncate">
          {options.find(([id]) => id === value)?.[1] || "Select model"}
        </span>
        <ChevronDown />
      </button>
      {pos && (
        <Popup
          anchor={pos}
          label={label}
          close={() => open(undefined)}
          items={options.map(([id, name]) => ({
            label: name,
            checked: id === value,
            action: () => change(id),
          }))}
        />
      )}
    </>
  );
}
export function Theme() {
  const [light, choose] = useState(
    localStorage.getItem("rivet.theme") === "light",
  );
  useLayoutEffect(() => {
    document.documentElement.dataset.theme = light ? "light" : "dark";
    localStorage.setItem("rivet.theme", light ? "light" : "dark");
  }, [light]);
  const name = light ? "Use dark theme" : "Use light theme";
  return (
    <button title={name} aria-label={name} onClick={() => choose(!light)}>
      {light ? <Moon /> : <Sun />}
    </button>
  );
}
export function Interactions() {
  const [pending, confirmDelete] = useState<{
    id: string;
    title: string;
    workspace: string;
  }>();
  const busy = app((s) => !!s.busy);
  const [menu, show] = useState<{ pos: Anchor; items: Item[] }>();
  useEffect(() => {
    function context(e: MouseEvent) {
      const target = e.target as HTMLElement;
      if (
        target.closest("input,textarea,dialog,[contenteditable]") ||
        window.getSelection()?.toString()
      )
        return;
      e.preventDefault();
      const r = target.getBoundingClientRect();
      const x = e.clientX || r.left,
        y = e.clientY || r.bottom;
      const id =
        target.closest<HTMLElement>("[data-session-id]")?.dataset.sessionId;
      if (id) {
        const { home, busy } = app.getState();
        const session = home?.sessions.find((s) => s.id === id);
        if (!busy && home && session) {
          show({
            pos: { x, y, top: y, width: 0 },
            items: [
              { label: "Open session", action: () => loadSession(id) },
              { label: "Branch conversation", action: () => branchSession(id) },
              {
                label: "Delete session",
                action: () =>
                  confirmDelete({
                    id,
                    title: session.title,
                    workspace: home.path,
                  }),
              },
            ],
          });
        }
        return;
      }
      const items: Item[] = [];
      if (!app.getState().busy)
        items.push({
          label: "New task",
          action: () => {
            clearTask();
            navigate("Workbench");
          },
        });
      items.push(
        { label: "Command palette", action: () => set({ palette: true }) },
        { label: "Files", action: () => navigate("Files") },
        { label: "Review changes", action: () => navigate("Changes") },
        { label: "Skills", action: () => navigate("Skills") },
        { label: "Settings", action: () => navigate("Settings") },
      );
      if (app.getState().page === "Workbench")
        items.splice(1, 0, {
          label: app.getState().output ? "Hide output" : "Show output",
          action: () => set({ output: !app.getState().output }),
        });
      show({ pos: { x, y, top: y, width: 0 }, items });
    }
    function press(e: MouseEvent) {
      const b = (e.target as Element).closest("button");
      if (
        !b ||
        b.disabled ||
        matchMedia("(prefers-reduced-motion: reduce)").matches
      )
        return;
      const r = b.getBoundingClientRect();
      const spark = document.createElement("i");
      spark.className =
        "pressFX " +
        (b.matches(".primary")
          ? "burst"
          : b.closest("nav")
            ? "dash"
            : b.matches(".picker,.reasoning")
              ? "diamond"
              : "ring");
      spark.style.left = (e.detail ? e.clientX : r.left + r.width / 2) + "px";
      spark.style.top = (e.detail ? e.clientY : r.top + r.height / 2) + "px";
      (b.closest("dialog") || document.body).append(spark);
      setTimeout(() => spark.remove(), 430);
    }
    document.addEventListener("contextmenu", context);
    document.addEventListener("click", press, true);
    return () => {
      document.removeEventListener("contextmenu", context);
      document.removeEventListener("click", press, true);
    };
  }, []);
  if (pending)
    return (
      <Modal title="Delete session?" close={() => confirmDelete(undefined)}>
        <p className="my-4 break-words">
          Permanently delete “{pending.title}” and its activity history? Project
          files will stay on disk.
        </p>
        <div className="flex justify-end gap-3">
          <button onClick={() => confirmDelete(undefined)}>Cancel</button>
          <button
            className="remove-session"
            disabled={busy}
            onClick={() => {
              confirmDelete(undefined);
              void deleteSession(pending.id, pending.workspace);
            }}
          >
            Delete session
          </button>
        </div>
      </Modal>
    );
  return menu ? (
    <Popup
      key={menu.pos.x + "-" + menu.pos.y}
      items={menu.items}
      anchor={menu.pos}
      label="Workspace actions"
      close={() => show(undefined)}
    />
  ) : null;
}
export function Agent() {
  const busy = app((s) => s.busy),
    approval = app((s) => !!s.approval),
    error = app((s) => !!s.error),
    status = task((s) => s.status),
    waiting = feed((s) => !!s.wait),
    tool = feed((s) => !!s.operation);
  const active = busy === "Running" || busy === "Streaming";
  const phase = approval
    ? "Approval"
    : active
      ? waiting
        ? "Retrying"
        : tool
          ? "Executing"
          : busy === "Streaming"
            ? "Responding"
            : "Working"
      : error || status === "failed" || status === "checks_failed"
        ? "Error"
        : status === "checks_passed"
          ? "Verified"
          : status === "answered"
            ? "Answered"
            : status === "unverified"
              ? "Unverified"
              : status === "cancelled"
                ? "Stopped"
                : "Idle";
  return (
    <span
      className="agentFace"
      data-active={active && !approval && !waiting}
      data-phase={phase}
      role="status"
    >
      <svg
        aria-hidden
        viewBox="0 0 40 32"
        fill="none"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinecap="round"
      >
        <path d="M20 8V4M3 16v6m34-6v6" />
        <circle cx="20" cy="3" r="2" fill="currentColor" />
        <rect x="6" y="8" width="28" height="21" rx="7" />
        {phase === "Error" ? (
          <path d="M12 15l5 5m-5 0 5-5m6 0 5 5m-5 0 5-5M17 26q3-4 6 0" />
        ) : (
          <g>
            <path d="M14 16v4m12-4v4" strokeWidth="4" />
            <path d="M17 24h6" />
          </g>
        )}
      </svg>
      {phase}
    </span>
  );
}
