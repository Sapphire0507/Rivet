import { invoke, isTauri } from "@tauri-apps/api/core";
import { listen } from "@tauri-apps/api/event";
import { create } from "zustand";

export type Page =
  | "Board"
  | "Preview"
  | "Output"
  | "Workbench"
  | "Sessions"
  | "Files"
  | "Changes"
  | "Models"
  | "Skills"
  | "Usage"
  | "Settings";
export type Summary = {
  model_steps: number | null;
  operations: number;
  failed_tools: number;
  recoveries: number | null;
  id: string;
  title: string;
  status: string;
  model: string;
  date: string;
  input: number | null;
  output: number | null;
  tokens: number | null;
};
export type Model = {
  protocol?: string;
  alias: string;
  tools: boolean;
  streaming: boolean;
  structured: boolean;
  reasoning: "toggle" | "effort" | "gemma" | null;
  id: string;
  provider: string;
  model: string;
  context: number;
  output: number;
};
export type Catalog = {
  models: Model[];
  preferred: string;
  providers: { name: string; connected: boolean }[];
  notice: string;
  notes: Record<string, string>;
};
export type Home = {
  read_only?: boolean;
  pending?: { id: string; paths: string[] }[];
  path: string;
  sessions: Summary[];
  policy: Record<string, string>;
  limits: Record<string, number>;
  providers: Record<string, string>;
};
export type Todo = { status: string; action: string; path?: string };
export type Entry = { role: string; content: string };
export type EventData = {
  trace_id?: string;
  model_call?: boolean;
  failed_generation?: boolean;
  recovery?: boolean;
  context_breakdown?: Record<string, number>;
  review?: string;
  operation?: number;
  protocol?: string;
  routing?: string;
  turn?: number;
  target?: string;
  skills?: string[];
  session?: string;
  depth?: number;
  approach?: string;
  todos?: Todo[];
  plan?: Todo[];
  iteration?: number;
  usage?: { total_tokens?: number; prompt_tokens?: number };
  tool?: string;
  request?: string;
  seconds?: number;
  changed?: string[];
  remaining?: number;
  http_status?: number;
  ok?: boolean;
  missing_evidence?: string;
  error?: string;
  context_fraction?: number;
  failure?: string;
  next_action?: string;
  role?: string;
  agent_id?: string;
  at?: number;
  context_limit?: number;
  estimated_input_tokens?: number;
  output_reserve?: number;
  available_tools?: string[];
};
export type Session = {
  id?: string;
  model: string;
  status: string;
  messages: Entry[];
  assessment?: string;
  question?: string;
  summary?: string;
  events: EventData[];
  todos: Todo[];
  approach: string;
  changed: string[];
  checks: {
    program: string;
    args: string[];
    status: number;
    timeout: boolean;
    stale?: boolean;
  }[];
};
type Approval = {
  token: string;
  level: string;
  name: string;
  args: Record<string, unknown>;
};
export type Packet = Approval & {
  kind: string;
  request: string;
  message: string;
  data: unknown;
  text: string;
};
type App = {
  page: Page;
  home?: Home;
  catalog?: Catalog;
  model: string;
  busy: string;
  error: string;
  notice: string;
  approval?: Approval;
  automatic?: boolean;
  inspector: boolean;
  output: boolean;
  menu: boolean;
  palette: boolean;
  draft: string;
  reasoning: boolean;
  mode: "run" | "ask";
  file: string;
  loading: boolean;
};
export const app = create<App>(() => ({
  page: "Workbench",
  reasoning: localStorage.getItem("rivet.reasoning") === "on",
  mode: "run",
  draft: "",
  model: "",
  busy: "",
  error: "",
  notice: "",
  inspector: true,
  output: false,
  menu: false,
  palette: false,
  file: "",
  loading: true,
}));
export const set = app.setState;
const empty: Session = {
  model: "",
  status: "idle",
  messages: [],
  events: [],
  todos: [],
  approach: "",
  changed: [],
  checks: [],
};
export const task = create<Session>(() => empty);
export const feed = create<{
  output: string;
  chunk: string;
  wait: string;
  operation: string;
}>(() => ({ output: "", chunk: "", wait: "", operation: "" }));
let events: EventData[] = [],
  output = "",
  chunk = "",
  timer = 0;
function flush() {
  clearTimeout(timer);
  timer = 0;
  const rows = events;
  events = [];
  const patch: Partial<Session> = {};
  let wait = feed.getState().wait,
    operation = feed.getState().operation;
  for (const e of rows) {
    if (e.session && !e.depth) patch.id = e.session;
    if (e.approach) patch.approach = e.approach;
    if (e.todos || e.plan) patch.todos = e.todos || e.plan;
    if (e.changed) patch.changed = e.changed;
    if (e.request) operation = e.request;
    if (e.tool) operation = "";
    if (e.remaining !== undefined)
      wait = e.remaining
        ? (e.http_status ? "HTTP " + e.http_status : "Rate limited") +
          " · retry in " +
          e.remaining +
          "s"
        : "";
  }
  if (rows.length)
    task.setState((s) => ({
      ...patch,
      events: [...s.events, ...rows].slice(-1200),
    }));
  feed.setState((s) => ({
    wait,
    operation,
    output: (s.output + output).slice(-250000),
    chunk: s.chunk + chunk,
  }));
  output = chunk = "";
}
const pending = new Map<
  string,
  { accept: (data: unknown) => void; reject: (reason: Error) => void }
>();
function receive(p: Packet) {
  if (p.kind === "disconnected") {
    for (const job of pending.values())
      job.reject(new Error("Runtime disconnected"));
    pending.clear();
    set({ approval: undefined, error: "Runtime disconnected. Restart Rivet." });
    return;
  }
  if (p.kind === "approval") {
    flush();
    set({ approval: p });
    return;
  }
  if (p.kind === "error" || p.kind === "result") {
    flush();
    const job = pending.get(p.request);
    pending.delete(p.request);
    if (p.kind === "error") job?.reject(new Error(p.message));
    else job?.accept(p.data);
    return;
  }
  if (p.kind === "event") events.push(p.data as EventData);
  if (p.kind === "chunk") chunk += p.text;
  if (p.kind === "output") output = (output + p.text).slice(-250000);
  if (!timer) timer = window.setTimeout(flush, 40);
}
export function problem(e: unknown) {
  set({ error: e instanceof Error ? e.message : String(e) });
}
function transmit(packet: Record<string, unknown>) {
  return invoke("dispatch", { packet });
}
export function rpc<T>(
  action: string,
  params: Record<string, unknown> = {},
): Promise<T> {
  if (!isTauri())
    return Promise.reject(
      new Error("Open Rivet Desktop to connect to the local runtime."),
    );
  const request = crypto.randomUUID();
  return new Promise((resolve, reject) => {
    pending.set(request, { accept: (value) => resolve(value as T), reject });
    transmit({ ...params, action, request }).catch((e) => {
      pending.delete(request);
      reject(e);
    });
  });
}
export function navigate(page: Page) {
  set({ page, menu: false, palette: false, notice: "" });
}
export function clearTask() {
  flush();
  task.setState(empty, true);
  feed.setState({ output: "", chunk: "", operation: "", wait: "" });
  set({
    page: "Workbench",
    error: "",
    notice: "",
    draft: "",
    output: false,
    palette: false,
    menu: false,
  });
}
export async function refreshHome() {
  const home = await rpc<Home>("home");
  set({ home, loading: false });
}
export async function discover(
  action = "models",
  params: Record<string, unknown> = {},
) {
  const catalog = await rpc<Catalog>(action, params);
  const current = app.getState().model;
  set({ catalog, model: current || catalog.preferred, notice: catalog.notice });
}
export async function job(label: string, fn: () => Promise<void>) {
  if (app.getState().busy) return;
  set({ busy: label, error: "", notice: "" });
  try {
    await fn();
  } catch (e) {
    problem(e);
  } finally {
    set({ busy: "", loading: false, approval: undefined, automatic: false });
    feed.setState({ wait: "", operation: "" });
  }
}
export async function boot() {
  if (!isTauri()) {
    set({
      loading: false,
      error:
        "Desktop runtime offline. Launch the Tauri window to work with a project.",
    });
    return;
  }
  await listen<Packet>("rivet", (e) => receive(e.payload));
  await job("Connecting", async () => {
    await refreshHome();
    await discover();
  });
}
export function stop() {
  set({ approval: undefined });
  transmit({ action: "stop" }).catch(problem);
}
export function revoke() {
  transmit({ action: "revoke" })
    .then(() => set({ automatic: false }))
    .catch(problem);
}
export function decide(allow: boolean, edits = false) {
  const token = app.getState().approval?.token;
  if (token)
    transmit({ action: "approve", token, allow, edits })
      .then(() => {
        if (app.getState().approval?.token === token)
          set({ approval: undefined, ...(edits ? { automatic: true } : {}) });
      })
      .catch(problem);
}
export function loadSession(id: string) {
  return job("Opening session", async () => {
    const session = await rpc<Session>("session", { id });
    clearTask();
    task.setState(session, true);
    set({ model: session.model, mode: "run" });
  });
}
export function run() {
  const { draft, model, mode, catalog, reasoning } = app.getState(),
    prompt = draft.trim();
  if (!prompt) return;
  if (!catalog?.models.some((m) => m.id === model)) {
    set({ error: "Select an available model in Models first." });
    return;
  }
  const before = task.getState();
  return job(mode === "run" ? "Running" : "Streaming", async () => {
    const id = mode === "run" ? before.id : undefined;
    set({ draft: "", page: "Workbench" });
    feed.setState({ chunk: "", output: "" });
    task.setState(
      {
        ...(!id ? empty : before),
        status: "running",
        model,
        messages: [
          ...(id ? before.messages : []),
          { role: "user", content: prompt },
        ],
      },
      true,
    );
    try {
      if (mode === "ask") {
        const reply = await rpc<{
          answer: string;
          usage: { total_tokens?: number };
        }>("ask", { prompt, model, reasoning });
        task.setState((s) => ({
          messages: [
            ...s.messages,
            { role: "assistant", content: reply.answer },
          ],
          events: [{ usage: reply.usage }],
          status: "answered",
        }));
        feed.setState({ chunk: "" });
      } else {
        const session = await rpc<Session>("run", {
          id,
          ollama_protocol: localStorage.getItem("rivet.protocol." + model),
          prompt,
          model,
          reasoning,
        });
        task.setState(session, true);
      }
    } catch (e) {
      set({ draft });
      task.setState({
        status:
          e instanceof Error && e.message === "Stopped"
            ? "cancelled"
            : "failed",
      });
      throw e;
    } finally {
      await refreshHome();
    }
  });
}

export function deleteSession(id: string, workspace: string) {
  return job("Deleting session", async () => {
    const { home, draft, page } = app.getState();
    if (
      !home ||
      home.path !== workspace ||
      !home.sessions.some((s) => s.id === id)
    )
      throw new Error("Session unavailable in this workspace.");
    await rpc("delete_session", { id });
    if (task.getState().id === id) {
      clearTask();
      set({ draft, page });
    }
    set({
      home: { ...home, sessions: home.sessions.filter((s) => s.id !== id) },
      notice: "Session deleted.",
    });
    await refreshHome();
  });
}

export function branchSession(id: string) {
  return job("Branching session", async () => {
    const session = await rpc<Session>("branch_session", { id });
    const draft = app.getState().draft;
    clearTask();
    task.setState(session, true);
    set({
      draft,
      model: session.model,
      mode: "run",
      notice:
        "Conversation copied. Files are shared. Run checks again for this branch.",
    });
    await refreshHome();
  });
}
