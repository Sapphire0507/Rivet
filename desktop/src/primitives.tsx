import {
  useEffect,
  useMemo,
  useDeferredValue,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { Copy, Check, X } from "lucide-react";
import { problem } from "./runtime";

export function Modal({
  title,
  close,
  children,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={title}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
    >
      <header>
        <strong>{title}</strong>
        <button aria-label="Close" onClick={close}>
          <X />
        </button>
      </header>
      {children}
    </dialog>
  );
}
export function CopyText({ text }: { text: string }) {
  const [copied, mark] = useState(false);
  return (
    <button
      title="Copy text"
      aria-label="Copy text"
      onClick={() =>
        navigator.clipboard
          .writeText(text)
          .then(() => {
            mark(true);
            setTimeout(() => mark(false), 1400);
          })
          .catch(problem)
      }
    >
      {copied ? <Check /> : <Copy />}
    </button>
  );
}
export function Lines({
  text,
  code = false,
  follow = false,
}: {
  text: string;
  code?: boolean;
  follow?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null),
    pinned = useRef(follow);
  const [pos, setPos] = useState(0),
    [size, setSize] = useState(600);
  const lines = useMemo(() => text.split("\n"), [text]),
    height = 22;
  const [query, edit] = useState(""),
    [index, choose] = useState(0);
  const filter = useRef<HTMLInputElement>(null);
  const q = useDeferredValue(query.toLowerCase());
  const matches = useMemo(() => {
    const rows: number[] = [];
    if (q)
      lines.forEach((line, i) => {
        if (line.toLowerCase().includes(q)) rows.push(i);
      });
    return rows;
  }, [lines, q]);
  const current = matches[index];
  useEffect(() => {
    if (current != null && ref.current)
      ref.current.scrollTop = Math.max(0, (current - 3) * height);
  }, [current]);
  useEffect(() => {
    if (!code) return;
    const onKey = (e: KeyboardEvent) => {
      if (
        (e.ctrlKey || e.metaKey) &&
        e.key === "f" &&
        !document.querySelector("dialog[open]")
      ) {
        e.preventDefault();
        filter.current?.focus();
        filter.current?.select();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [code]);
  const start = Math.max(
      0,
      Math.min(lines.length - 1, Math.floor(pos / height)) - 10,
    ),
    end = start + Math.ceil(size / height) + 21;
  useEffect(() => {
    const el = ref.current!;
    const ro = new ResizeObserver(() => setSize(el.clientHeight));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  useEffect(() => {
    const el = ref.current!;
    if (pinned.current) el.scrollTop = el.scrollHeight;
  }, [text]);
  return (
    <>
      {code && (
        <div className="line-search">
          <input
            ref={filter}
            type="search"
            aria-label="Find in file"
            placeholder="Find in file  ·  Ctrl F"
            value={query}
            onChange={(e) => {
              edit(e.target.value);
              choose(0);
            }}
            onKeyDown={(e) => {
              if (e.key === "Enter" && matches.length)
                choose(
                  (index + (e.shiftKey ? -1 : 1) + matches.length) %
                    matches.length,
                );
            }}
          />
          <small>
            {query
              ? matches.length
                ? index + 1 + " / " + matches.length
                : "No results"
              : lines.length.toLocaleString() + " lines"}
          </small>
        </div>
      )}
      <div
        ref={ref}
        role="region"
        aria-label={code ? "File contents" : "Command output"}
        tabIndex={0}
        className="lines"
        onScroll={(e) => {
          const el = e.currentTarget;
          setPos(el.scrollTop);
          pinned.current =
            follow && el.scrollHeight - el.scrollTop - el.clientHeight < 36;
        }}
      >
        <div
          style={{ height: lines.length * height, paddingTop: start * height }}
        >
          {lines.slice(start, end).map((l, i) => (
            <div
              key={i + start}
              className={
                i + start === current
                  ? "found"
                  : l.startsWith("+")
                    ? "added"
                    : l.startsWith("-")
                      ? "removed"
                      : ""
              }
            >
              {code && <span>{start + i + 1}</span>}
              {l}
            </div>
          ))}
        </div>
      </div>
    </>
  );
}
export function Mark() {
  return (
    <svg viewBox="0 0 40 40" className="mark" aria-hidden>
      <path
        fill="currentColor"
        d="M3 4h23l10 9v7l-8 7 9 10H26L12 21h12l4-4-5-5H3zM3 16h8v21H3z"
      />
    </svg>
  );
}

export function Drawing() {
  // Exploded fastener. Each ring has a visible front edge and a hidden rear construction line.
  return (
    <svg className="drawing" viewBox="0 0 280 190" aria-hidden>
      <defs>
        <pattern id="dots" width="13" height="13" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r=".8" fill="#817061" />
        </pattern>
        <linearGradient id="metal">
          <stop stopColor="#6a3926" />
          <stop offset=".35" stopColor="#ed9761" />
          <stop offset=".55" stopColor="#994c29" />
          <stop offset="1" stopColor="#39231e" />
        </linearGradient>
      </defs>
      <rect width="280" height="190" fill="url(#dots)" opacity=".58" />
      <g stroke="#886047" fill="none" strokeWidth=".8">
        <path
          d="M5 39h270M5 150h270M54 9v172M226 9v172"
          strokeDasharray="3 5"
        />
        {[54, 226].flatMap((x) =>
          [39, 150].map((y) => (
            <path
              key={x + "-" + y}
              d={"M" + (x - 5) + " " + y + "h10m-5 -5v10"}
              stroke="#ffac74"
            />
          )),
        )}
      </g>
      <g
        transform="translate(139 96) rotate(38)"
        stroke="#ffad76"
        strokeWidth="1.2"
        fill="#231c19"
      >
        <path d="M0 -115V118" strokeDasharray="4 4" opacity=".6" />
        <path fill="url(#metal)" d="M-20 -46v114a20 8 0 0 0 40 0V-46z" />
        {Array.from({ length: 10 }, (_, i) => (
          <path
            key={i}
            transform={"translate(0 " + (i * 6 + 11) + ")"}
            d="M-21 -2q18 12 42 1v5q-22 12-42-1z"
            fill="#4a2b1e"
          />
        ))}
        <path d="M-38 -15v8a38 14 0 0 0 76 0v-8" fill="url(#metal)" />
        <ellipse cy="-15" rx="38" ry="14" fill="#47291d" />
        <ellipse cy="-15" rx="22" ry="8" fill="#1b1817" />
        <path d="M-20 -46v30a20 7 0 0 0 40 0v-30" fill="url(#metal)" />
        <path d="M-43 -62v14a43 16 0 0 0 86 0v-14" fill="url(#metal)" />
        <ellipse cy="-62" rx="43" ry="16" fill="#af5b35" />
        <ellipse cy="-63" rx="37" ry="12" fill="#784125" />
        <path d="M-17 -65l8-5h17l9 5-8 6H-8Z" fill="#281a15" />
        <ellipse
          cy="86"
          rx="24"
          ry="9"
          fill="none"
          strokeDasharray="4 4"
          opacity=".7"
        />
      </g>
    </svg>
  );
}
