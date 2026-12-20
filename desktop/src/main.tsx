import { Theme, Interactions } from "./interactions";
import {
  Component,
  lazy,
  Suspense,
  useState,
  useEffect,
  type ReactNode,
} from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ArrowRight,
  ChevronDown,
  Command,
  Cpu,
  Library,
  Files,
  Folder,
  GitCompare,
  History,
  Menu,
  PanelLeft,
  Plus,
  Search,
  Settings,
  ShieldCheck,
  SquareTerminal,
  X,
} from "lucide-react";
import { MotionConfig, motion } from "motion/react";
import {
  app,
  task,
  set,
  navigate,
  boot,
  loadSession,
  job,
  rpc,
  refreshHome,
  clearTask,
  decide,
  problem,
  type Page,
} from "./runtime";
import { Modal, Mark } from "./primitives";
import { Workbench } from "./workbench";
import "@fontsource-variable/inter/index.css";
import "@fontsource/ibm-plex-mono/latin-400.css";
import "./workbench.css";
const Pages = lazy(() => import("./pages"));
const links = [
  ["Workbench", SquareTerminal],
  ["Sessions", History],
  ["Files", Files],
  ["Changes", GitCompare],
  ["Models", Cpu],
  ["Skills", Library],
  ["Usage", Activity],
  ["Settings", Settings],
] as const;
function Palette() {
  const [q, edit] = useState("");
  const entries = links.filter(([name]) =>
    name.toLowerCase().includes(q.toLowerCase()),
  );
  return (
    <Modal title="Go to" close={() => set({ palette: false })}>
      <input
        aria-label="Search pages"
        autoFocus
        placeholder="Find a page…"
        value={q}
        onChange={(e) => edit(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === "Enter" && entries[0]) navigate(entries[0][0]);
        }}
      />
      {entries.map(([name, Icon]) => (
        <button key={name} className="file" onClick={() => navigate(name)}>
          <Icon />
          {name}
        </button>
      ))}
    </Modal>
  );
}
function Consent() {
  const p = app((s) => s.approval);
  const editable =
    p &&
    p.level === "modify" &&
    ["write_file", "edit_file", "batch_edit", "batch_write"].includes(p.name);
  return p ? (
    <Modal title={"Approval required · " + p.name} close={() => decide(false)}>
      <p>
        {p.level === "command"
          ? "Host access can read credentials, use the network or modify files outside this project."
          : p.name === "web_search"
            ? "Send the query to DuckDuckGo. If unavailable, Rivet will try Stack Overflow. Results are untrusted."
            : "Review the exact operation before granting access."}
      </p>
      {p.name === "batch_write" && Array.isArray(p.args.files) && (
        <strong>
          Review all {p.args.files.length} files before approving this batch.
        </strong>
      )}
      <pre>
        {Object.entries(p.args)
          .map(
            ([k, v]) =>
              k +
              "\n" +
              (typeof v === "string" ? v : JSON.stringify(v, null, 2)),
          )
          .join("\n\n")}
      </pre>
      {editable && (
        <p className="scope">
          “Approve for me” allows file creation, replacements and edits in this
          workspace until this run ends. Commands, moves, deletions and searches
          online still need separate approval.
        </p>
      )}
      <div className="flex flex-wrap gap-2 justify-end">
        {editable && (
          <button onClick={() => decide(true, true)}>Approve for me</button>
        )}
        <button onClick={() => decide(false)}>Deny</button>
        <button className="primary" onClick={() => decide(true)}>
          Approve once
        </button>
      </div>
    </Modal>
  ) : null;
}
function Project({ close }: { close: () => void }) {
  const path = app((s) => s.home?.path);
  return (
    <Modal title="Open workspace" close={close}>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const path = new FormData(e.currentTarget).get("path");
          close();
          job("Opening", async () => {
            await rpc("open", { path });
            clearTask();
            set({ file: "" });
            await refreshHome();
          });
        }}
      >
        <label>
          Local directory
          <input required defaultValue={path} name="path" />
        </label>
        <p>
          Switching clears the current draft. Saved sessions stay with their
          project.
        </p>
        <button className="primary">
          Open directory <ArrowRight />
        </button>
      </form>
    </Modal>
  );
}
function Nav({ page }: { page: Page }) {
  const sessions = app((s) => s.home?.sessions),
    busy = app((s) => s.busy),
    id = task((s) => s.id);
  return (
    <nav aria-label="Main">
      <header>
        <Mark />
        Rivet
        <button
          aria-label="Close navigation"
          className="mobile ml-auto"
          onClick={() => set({ menu: false })}
        >
          <X />
        </button>
      </header>
      <button className="new" disabled={!!busy} onClick={clearTask}>
        <Plus />
        New task<kbd>Ctrl N</kbd>
      </button>
      {links.slice(0, 4).map(([name, Icon]) => (
        <button
          key={name}
          aria-current={name === page ? "page" : undefined}
          onClick={() => navigate(name)}
        >
          <Icon />
          {name}
        </button>
      ))}
      <h3>Recent sessions</h3>
      <section className="scroll">
        {sessions?.slice(0, 14).map((s) => (
          <button
            key={s.id}
            disabled={!!busy}
            title={s.title}
            data-session-id={s.id}
            aria-haspopup="menu"
            onClick={() => loadSession(s.id)}
            aria-current={id === s.id ? "true" : undefined}
          >
            <i className={s.status} />
            <span className="truncate">{s.title}</span>
          </button>
        ))}
        {!sessions?.length && <small>No recent sessions</small>}
      </section>
      <div className="tail">
        {links.slice(4).map(([name, Icon]) => (
          <button
            key={name}
            aria-current={name === page ? "page" : undefined}
            onClick={() => navigate(name)}
          >
            <Icon />
            {name}
          </button>
        ))}
      </div>
    </nav>
  );
}
function Status() {
  const events = task((s) => s.events),
    busy = app((s) => s.busy),
    model = app((s) => s.model),
    catalog = app((s) => s.catalog);
  const active = catalog?.models.find((m) => m.id === model);
  const usage = events.filter((e) => e.usage?.total_tokens != null),
    context = events.findLast(
      (e) => e.context_fraction != null,
    )?.context_fraction;
  return (
    <footer>
      <span>
        <i className={busy ? "busy" : ""} />
        {busy || (active ? "Ready" : "No active model")}
      </span>
      <button onClick={() => navigate("Models")}>
        <Cpu />
        {active?.alias || model}
      </button>
      <span className="ml-auto">
        {usage.length
          ? usage
              .reduce((a, e) => a + (e.usage?.total_tokens ?? 0), 0)
              .toLocaleString() + " tokens"
          : "— tokens"}
        {context != null ? " · " + Math.round(context * 100) + "% context" : ""}
      </span>
      <button onClick={() => navigate("Settings")}>
        <ShieldCheck />
        Policy
      </button>
    </footer>
  );
}
function App() {
  const page = app((s) => s.page),
    menu = app((s) => s.menu),
    palette = app((s) => s.palette),
    busy = app((s) => s.busy),
    home = app((s) => s.home),
    error = app((s) => s.error),
    notice = app((s) => s.notice);
  const [project, show] = useState(false),
    [rail, collapse] = useState(true);
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (document.querySelector("dialog[open]")) return;
      if (e.key === "Escape")
        set({
          menu: false,
          inspector: innerWidth > 1000 && app.getState().inspector,
        });
      if (!(e.ctrlKey || e.metaKey)) return;
      if (e.key === "k") {
        e.preventDefault();
        set({ palette: true });
      }
      if (e.key === "n" && !app.getState().busy) {
        e.preventDefault();
        clearTask();
      }
      if (e.key === "`") {
        e.preventDefault();
        navigate("Workbench");
        set({ output: !app.getState().output });
      }
    };
    const query = matchMedia("(max-width:1000px)");
    const resize = () => set({ inspector: !query.matches, menu: false });
    resize();
    query.addEventListener("change", resize);
    window.addEventListener("keydown", key);
    return () => {
      window.removeEventListener("keydown", key);
      query.removeEventListener("change", resize);
    };
  }, []);
  return (
    <div
      className={"shell " + (menu ? "open " : "") + (rail ? "" : "collapsed")}
    >
      {menu && (
        <button
          className="veil"
          aria-label="Close menu"
          onClick={() => set({ menu: false })}
        />
      )}
      <Nav page={page} />
      <main>
        <header className="top">
          <button
            aria-label="Toggle navigation"
            onClick={() =>
              innerWidth <= 760 ? set({ menu: !menu }) : collapse(!rail)
            }
          >
            <Menu className="mobile" />
            <PanelLeft className="desktop" />
          </button>
          <button
            className="project"
            disabled={!!busy}
            title={home?.path}
            onClick={() => show(true)}
          >
            <Folder />
            <span className="truncate">
              {home?.path.split("/").pop() || "Workspace"}
            </span>
            <ChevronDown />
          </button>
          <span className="crumb">/</span>
          <span>{page}</span>
          <button
            className="find ml-auto"
            aria-label="Command palette"
            onClick={() => set({ palette: true })}
          >
            <Search />
            <span>Go to…</span>
            <kbd>Ctrl K</kbd>
            <Command className="hidden" />
          </button>
          <Theme />
        </header>
        {(error || notice) && (
          <div
            className={"notice " + (error ? "bad" : "")}
            role={error ? "alert" : "status"}
          >
            {error || notice}
            <button
              className="ml-auto"
              aria-label="Dismiss"
              onClick={() => set({ error: "", notice: "" })}
            >
              <X />
            </button>
          </div>
        )}
        <motion.div
          className="surface"
          key={page}
          initial={{ opacity: 0.6, y: 5 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.14 }}
        >
          {page === "Workbench" ? (
            <Workbench />
          ) : (
            <Suspense fallback={<p role="status">Opening {page}…</p>}>
              <Pages page={page} />
            </Suspense>
          )}
        </motion.div>
      </main>
      <Status />
      <Interactions />
      {palette && <Palette />}
      {project && <Project close={() => show(false)} />}
      <Consent />
    </div>
  );
}
class Boundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    return this.state.failed ? (
      <div role="alert">
        Workspace unavailable.{" "}
        <button onClick={() => location.reload()}>Reload</button>
      </div>
    ) : (
      this.props.children
    );
  }
}
createRoot(document.getElementById("root")!).render(
  <Boundary>
    <MotionConfig reducedMotion="user">
      <App />
    </MotionConfig>
  </Boundary>,
);
boot().catch(problem);
