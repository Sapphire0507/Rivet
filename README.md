# Rivet

See the [19 December runtime update](docs/improvements/RUNTIME_UPDATE.md) for the latest scheduling, command isolation, local MCP, memory and verification behavior. Earlier release notes below describe the initial preview.

## Try the harness update

Read the [implementation report](docs/improvements/IMPLEMENTATION_REPORT.md) and [host execution precautions](docs/improvements/SECURITY.md). After installing the Python package, start Ollama with qwen3:0.6b available and run `rivet --model smoke` in a disposable directory. Try “Create a.txt containing only alpha then b.txt containing only beta.” Inspect both files. Eligible adaptive local tasks use automatic batching. Set `auto_batch = false` in the existing `[agent]` section to compare single writes. The default `repair_attempts = 4` bounds corrections alongside call and iteration limits.

Run `python -m rivet.ablation --profile smoke --repeat 2` for JSON lines. Desktop saves its own comparisons under **Usage → Harness comparison**. Use **Settings → Inspect runtime** to review notes, schemas, skills and the project map. Add guidance at `skills/debug/SKILL.md` inside your project and request the debug skill. It supplies text only. In agent mode, reply to a clarification in the same session.

For a fresh Linux installation, extract `desktop/dist-linux/Rivet-linux-x86_64.tar.gz` and run `sh rivet/install.sh` from the extraction directory. The installer refuses an existing installation. For development use the checkout commands below.

## Connect FreeAI

Open **Settings → freeai → Connect**. Paste the token only in the password field. Saving to the desktop wallet is optional. In the CLI, use `/key freeai` for wallet storage or `/key-session freeai` for one session. The environment variable is `FREEAI_API_KEY`. When using your own configuration, copy the `[providers.freeai]` section from rivet/default.toml.

Use `/models` to see the current catalog. If available, select `/model fa-coding` for the coding route. The picker accepts models marked free and IDs ending in `:free` when the flag is absent. Explicit negative flags are respected. FreeAI may route requests to another model. Agent events record the reported model when provided. This hosted provider receives the selected chat and tool context. See the [FreeAI API reference](https://www.freeai.com/docs).

## Local Python drafting

Newly detected Ollama coder profiles start with a 6,144 token context and 1,536 output tokens. Scoped retries may request plain source for a fixed Python path. A single complete Markdown wrapper can be removed when the resulting Python compiles. Approval, path, syntax and project checks still apply. Compiling successfully does not prove the application works.

## Open Rivet Desktop

Run `.venv/bin/rivet desktop` from this checkout. Desktop shares the Python runtime and session database with the CLI. In Settings, **Use saved key** reads the selected provider’s credential. **Save in desktop wallet** is optional. Either action can open a system wallet prompt.

For a fresh build, install the [Tauri prerequisites](https://v2.tauri.app/start/prerequisites/) and the Python development environment, then run `cd desktop && npm ci && npm run tauri build -- --no-bundle`. Keep the checkout and virtual environment together. See the [UI plan](docs/ui/DESIGN.md).

## Open the interactive CLI

From this checkout with its development environment installed, run `.venv/bin/rivet --model smoke` for the local qwen3:0.6b profile. Type a prompt at **You ›** and press Enter. A thinking spinner runs during inference in an interactive terminal. Multiline pastes stay together in terminals with bracketed paste. For other terminals type `/paste`, paste your text, then type `/end` on a separate line. Use `/models` to refresh installed Ollama models and authenticated provider catalogs, `/model NAME` to switch into a fresh session, `/new` to clear conversation context and `/quit` to exit.

Python coding-agent runtime for Linux. Development preview. Read [validation status](STATUS.md) and [architecture](docs/architecture.md) before using it on an important repository.

## Install

Python 3.12+ and uv. From the project directory run

    uv venv
    source .venv/bin/activate
    uv pip install -e '.[dev]'
    rivet config validate
    rivet models list
    rivet doctor

An existing development installation can be activated with just the source line. The doctor lists advertised IDs without running generation. Missing optional providers are reported independently. Use an alias from the list whose model ID is installed or available to your account.

## Configure

    mkdir -p "${XDG_CONFIG_HOME:-$HOME/.config}/rivet"
    cp -n rivet/default.toml "${XDG_CONFIG_HOME:-$HOME/.config}/rivet/config.toml"

Edit this trusted file or use --config PATH. Follow [the bundled example](rivet/default.toml). The provider URL includes the API version. Native Ollama profiles use /api with type="ollama". Older profiles still use the compatible /v1 interface. A llama.cpp server with the same protocol can use its own URL. Use HTTPS or loopback HTTP. Keep local servers private. For compatible endpoints, the tools setting on a model selects native calls when true and a single CALL JSON text protocol when false. Use ask for inference without tools. Context and output are token budgets. Role overrides under routing map role names to aliases. Cross-profile delegation requires approval. No automatic fallback.

### Connect a provider and discover models

For Google AI Studio, run `rivet --key gemini` or enter `/key gemini` in the interactive CLI. Use the hidden prompt for your [AI Studio key](https://aistudio.google.com/apikey). Select `/model g4-26b` or `/model g4-31b` if available. For subsequent launches you can supply `GEMINI_API_KEY` through your environment. A custom TOML needs the `[providers.gemini]` section from [default.toml](rivet/default.toml). Rivet uses [Google’s OpenAI-compatible endpoint](https://ai.google.dev/gemini-api/docs/openai). Type `/key` to see providers configured for key entry.

Run `rivet --key groq` or type `/key groq` inside Rivet. Enter the key at the hidden prompt only. Rivet validates it by fetching the provider catalog. A rejected key leaves the previous environment value unchanged. Rivet saves a validated key in the Linux desktop Secret Service using Python keyring. The entry is scoped to provider name, endpoint URL and variable name. Exported shell variables take priority on startup. If the desktop vault is unavailable, Rivet keeps the entered key in memory for this process only. Use `/forget gemini` or `/forget groq` to delete a saved entry. Clear any exported shell variable separately.

Run `rivet models list` or type `/models` after installing a model. Discovery queries local Ollama and configured providers with credentials at interactive startup and on refresh. Existing profiles retain their aliases. The picker shows installed local models and the two [free Gemma 4 models](https://ai.google.dev/gemini-api/docs/pricing#gemma-4) from AI Studio. Quotas still apply. Other hosted models are hidden because account pricing can vary. This is a display filter. Explicit full names and saved profiles can still use billable models. Rivet derives short names from model IDs and adds a suffix for collisions. Select the exact displayed profile with `/model NAME`, `rivet --model NAME` or `rivet models use NAME`. The last command saves the selection only. Startup and model discovery never open the wallet. Load a saved key with `/unlock gemini` or `rivet --unlock gemini`. Use `/key-session gemini` to enter a key without saving it. Environment keys load automatically.

A trusted OpenAI-compatible provider needs only a provider table with an HTTPS base_url and a distinct api_key_env variable name. Use `/key PROVIDER` with its table name. Rivet does not guess which service owns your key. Catalog membership alone does not guarantee chat or tool support.

For Groq, use a fresh key from your secret manager. In Bash the following reads it without echo or a literal in shell history.

    read -rsp 'Groq key: ' GROQ_API_KEY && export GROQ_API_KEY
    printf '\n'
    rivet doctor
    rivet --model oss20 ask 'Reply with OK'
    unset GROQ_API_KEY

A hosted run sends selected source, task and tool results to that endpoint and may consume quota. Model discovery does not establish tool compatibility. Rate limits stop the request. Respect the indicated delay before retrying.

## Work in a project

Activate the environment, change directory to the target root and run one of the following.

    rivet --model smoke --stream ask 'Explain a Python generator. /no_think'
    rivet --model local4 run 'Inspect the test layout and summarize it.'
    rivet models use local17
    rivet
    rivet sessions
    rivet history SESSION_ID
    rivet resume SESSION_ID 'Continue after reviewing the current files.'
    rivet diff

Use /quit to leave interactive mode or Ctrl+C to cancel. The smoke profile selects qwen3:0.6b explicitly. A session retains its iteration and call budgets. Inspect files after interrupted operations. Resume without a follow-up displays the last completed answer. Use a new session when budgets are exhausted. Keep model aliases and endpoints stable for saved sessions.

## Security and interpretation

Read tools operate without prompts inside the chosen root. Hidden paths, common secret names, symlinks, hard links and oversized files are restricted. This cannot identify every credential in source. Keep private material out of the workspace. Read before modifying an existing file. Large truncated files require another editing workflow. Inspect each proposed change. Only type yes after reviewing it. Commands and deletion cannot be automatically approved. Noninteractive prompts are rejected. A network deny policy disables commands and cross-profile switches. Explicit provider requests still use the network.

Approved processes have host access, including the network and files beyond the project. Git can run repository-controlled helpers. Commands may change files without separate file prompts. Use a disposable VM or container for untrusted software. Changed paths reflect filesystem tools. Inspect Git separately for command changes. A passing check records the latest model-designated verification command's exit status. Review the command and its coverage yourself.

SQLite at ~/.local/state/rivet/history.sqlite stores unencrypted conversations, indexed terms and tool output. Protect it as source code. The CLI displays tasks, plans, command output and check details. Keep terminal captures private. No provider key is needed in TOML.

## Verify and evaluate

    ruff format --check rivet tests
    ruff check rivet tests
    mypy rivet
    pytest -q
    python -m build --wheel
    python -m rivet.evaluate --models smoke --cases locate
    python -m rivet.evaluate --models local17 local4 small oss20 oss120 qwen27 --repeat 3 > results.jsonl

The last command uses hosted quota. Cases and pass criteria live in [evaluate.py](rivet/evaluate.py). Each trial uses a fresh temporary project, automatically permits fixture writes, disables delegation and asks before executing generated code. Review the generated files before approval. Noninteractive runs cannot pass executable checks. JSON lines go to stdout and summaries to stderr. A provider error stops that profile. CPU and peak RSS measure the harness process, excluding the inference server. Text checks are heuristics. Compare repeated trials under the same conditions.

Commands prefer executables from an activated Python virtual environment (VIRTUAL_ENV), followed by system paths. Review the resolved executable in each approval prompt. Activate the target environment before starting Rivet.

## Prompt cost controls

Agent turns default to adaptive tool selection. A greeting has no tools. Source questions start with read and search tools. Implementation requests add edits and commands. Additional tools are selected by task terms or exposed through load_tools on a later model turn. Permission checks apply independently. Some requests may need an extra round trip. English task matching is heuristic. To keep the broad catalog on ordinary turns, put `tool_exposure = "full"` in the desired model table. Direct listings and simple symbol lookups still use focused steps. The lookup checks that the answer cites a returned location. A literal match could be a reference instead of the definition.

Each model can set `history_result_bytes = 2048` to adjust the per-result limit for older successful tool exchanges. Rivet marks shortened output and retains the latest exchange and errors subject to the overall context budget. Original bounded results remain in SQLite. Use `rivet history SESSION_ID` to see tool counts, input estimates, timing and actual usage where available. Estimates are approximate.

## Implementation plans and checklists

For larger build requests Rivet asks the selected model for an approach and ordered file changes before allowing implementation. Rivet turns the proposed files into a checklist. Explicit file creation requests can use the named files directly to avoid an extra inference turn. For new local projects, Rivet focuses on one planned write at a time. Existing approval settings still apply.

Use `/plan` to review the approach and checklist or `/todo` to view progress. Session snapshots include both. A successful write or edit completes a file item. When tests are requested, Rivet tracks the latest verification command separately and reopens the check after edits. A checkmark confirms the operation succeeded. Review generated content and test coverage independently.

## Local CPU profiles

The bundled default is smoke (qwen3:0.6b). Other native aliases are lfm350, lfm700 and lfm17. Use /models to see what is installed. Rivet never substitutes another model. To try these settings from this checkout with an existing personal config, run the following command.

    rivet --config rivet/default.toml --model smoke

To keep the settings, merge the providers.ollama table and selected model tables into your trusted config. The example uses two CPU threads, 4096 context tokens, a 768-token generation ceiling and ten minutes of model residency. Adjust threads for your CPU or omit it for Ollama defaults. On supported models reasoning="none" disables thinking. Remove that field for models without thinking support.

Native tool turns use [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs). Give small models concrete paths and short tasks, for example “Create demo/add.py with a function add(a, b) that returns their sum.” A simple write can finish with a local receipt. For multiple files, start with “Create a folder called demo.” and put each filename and requirement on a numbered line. Add a separate line such as “Run python -m unittest discover -s demo” for verification. Check the proposed command before approving. A syntax check or a matching import cannot establish correctness.

Local tool previews have a byte cap even for the latest result. Use exact edits for large files. The full bounded tool output stays in session storage. Timing and token counts come from the [Ollama chat API](https://docs.ollama.com/api/chat).

## Rate limits and verification

Rivet retries chat requests rejected with HTTP 429, 502, 503 or 504, including streaming requests rejected before any content arrives. The countdown appears on stderr. Press Ctrl+C to stop. Redirected output gets a single notice per wait. The rejected inference request is retried with the same messages, model and tools. Completed commands and approvals are never replayed by this retry loop. Network failures and interrupted streams are not automatically replayed.

Defaults apply to each inference request independently. Set these fields in an existing provider table such as [providers.groq] to tune them.

    rate_retries = 3
    rate_wait_seconds = 120

The second setting caps cumulative waiting for this request. A longer server delay stops recovery rather than retrying early. Set rate_retries to zero to disable retries. Rivet honors Retry-After seconds and HTTP dates. Missing or malformed values use increasing delays of 2, 4 and 8 seconds by default. Doctor and model discovery do not wait through rate limits.

Interactive terminals use Rich for Markdown, syntax highlighting, model and session tables, approval panels, tool activity and answers. Streaming ask output remains plain incrementally printed text. Use rivet sessions to see saved outcomes. A checks_passed outcome means the last current verification command exited successfully. It does not certify task scope or test quality. A later write, an intervening command or a new prompt prevents reuse of that pass. If final generation fails, Rivet reports a local verification summary and records the provider error. Older failed sessions ending in a successful verified command immediately followed by a rate limit are reinterpreted when read, without migrating stored data.

### Standalone Linux desktop package

For x86-64 Linux with KDE, WebKitGTK 4.1 and GTK 3, extract the archive and run `./rivet/install.sh`. This installs Rivet for your account under `~/.local/opt/rivet`, registers the Development menu entry and adds a desktop shortcut. The default workspace is `~/Rivet Projects`. Select another folder in the workbench. The installed app includes Python and its runtime dependencies. Ollama and project toolchains remain external.

To rebuild from the repository root with a uv-managed Python virtual environment, development dependencies, Node, Rust and Tauri build prerequisites installed, run the following commands.

```sh
(cd desktop && npm ci && npm run build)
(cd desktop/src-tauri && cargo build --locked --release --features custom-protocol)
app=$(.venv/bin/python desktop/package_linux.py)
desktop/archive-linux.sh "$app"
timeout 90 .venv/bin/python desktop/test_bundle.py "$app"
```

The archive is written to `desktop/dist-linux/Rivet-linux-x86_64.tar.gz`. The installer stops if the destination already exists.

### Workbench controls

The sun or moon in the toolbar switches themes. Right-click the workspace for common commands. Text fields retain their standard editing menu. Use the arrow keys, Enter and Escape in the model and usage menus. Desktop remembers the theme and Reasoning preference locally.

Reasoning starts off for faster testing. It changes the request sent by both Agent and Ask, independently of planning and verification. Supported Ollama models use the native thinking switch. AI Studio Gemma 4 requests minimal or high thinking. GPT-OSS uses low or medium effort. An unavailable toggle leaves the configured model behavior unchanged.

### Agent search, batch edits and approval

- Ask Agent to “Search the web for Python sqlite3 connection pooling”. The network approval shows the outbound query. Keep private data out of searches. Rivet requests DuckDuckGo HTML results and falls back to Stack Overflow question titles and links when public search is unavailable. It never opens result pages. Both services can rate-limit requests. No API key is required.
- Ask Agent to “Read both files, then use batch_edit to change the labels across files”. Give each replacement a path, unique old text and new text. Up to 24 edits run in order. Rivet checks every target against its last read before writing. Writes are atomic per file. If a later write fails, Rivet attempts rollback without overwriting concurrent changes. Inspect the reported paths if rollback fails.
- **Approve for me** authorizes workspace file creation, replacement and edits for this run including delegated work. Use **Auto-approving edits · Stop** to revoke future automatic edits. Commands, moves, deletion and searches still require separate consent under the default policy. The grant expires before another prompt. **Approve once** retains individual review.

### Create and replace files together

In Agent mode, try “Create demo/a.py then demo/b.md in one batch using batch_write.” A model can submit up to 24 distinct workspace targets in one call. A mixed request can include existing files after reading them. The tool expects complete contents for every file.

```json
{"files":[{"path":"demo/a.py","content":"print(42)\n"},{"path":"demo/b.md","content":"Run python demo/a.py\n"}]}
```

Review all files in the [approval dialog](docs/ui/evidence/black/batch.png). One approval covers the batch unless edits are already authorized. Full replacements of shortened previews are blocked. Use batch_edit for targeted replacements. Rivet validates paths and stale reads first, then writes sequentially. Rollback is best effort and empty directories may remain. Small local models may use smaller groups or retry individual files when output limits prevent a batch.
