# Agent Loadouts

**English** | [Türkçe](README.tr.md)

Agent Loadouts is a local web dashboard (`127.0.0.1:8765`) for managing AI Agent Skills and MCP server profiles. It runs on the Python 3.10+ standard library with zero third-party packages and works offline with Antigravity, Gemini CLI, `skill-switch`, and `mcp-switch`.

## Quick Start

### Download a Release Archive

- [Agent Loadouts v1.2.1 (English Edition .zip)](https://github.com/YigitKw/Agent-Loadouts/releases/download/v1.2.1/agent-loadouts-en-v1.2.1.zip)
- [Agent Loadouts v1.2.1 (Turkish Edition .zip)](https://github.com/YigitKw/Agent-Loadouts/releases/download/v1.2.1/agent-loadouts-tr-v1.2.1.zip)

### Install with an AI Agent

Install the companion skill directly via `skills`:

```bash
npx skills add YigitKw/Agent-Loadouts
```

Or download/clone this repository, open it in Antigravity, Claude Code, Cursor, or Codex, and send:

> Read `AGENTS.md`, install Agent Loadouts on this machine, and verify with `agent-loadouts --doctor`.

### Install from a Terminal

```bash
git clone https://github.com/YigitKw/Agent-Loadouts.git
cd Agent-Loadouts
python -m pip install --no-deps --no-build-isolation -e .
agent-loadouts
```

You can also install it in an isolated environment with `pipx install .` or `uv tool install .`. On Windows, double-click `Launch-SwitchUI.bat` (or `Launch-SwitchUI-EN.bat` for the English-only edition). On macOS and Linux, run `./launch-switch-ui.sh`.

### CLI Commands

```bash
agent-loadouts                 # Start on 127.0.0.1:8765 and open the browser
agent-loadouts-en              # Start in English-only mode (hides TR controls)
agent-loadouts-tr              # Start in Turkish mode (includes TR/EN term toggle)
agent-loadouts --port 9000     # Bind to a different localhost port
agent-loadouts --no-open       # Start the server without opening a browser tab
agent-loadouts --doctor        # Initialize starter profiles and print a JSON report
agent-loadouts --list-packs    # Print curated upstream skill packs as JSON
```

## Using the Dashboard

### First Run and Auto-Discovery

Running `agent-loadouts` or `agent-loadouts --doctor` on a new machine scans your existing skills folder and `mcp_config.json`. It creates starter profiles (`default`, `all`, and `minimal`) without modifying or deleting your active setup. If `mcp_config.json` contains invalid JSON, Agent Loadouts leaves it untouched and displays a warning banner instead of writing an empty configuration.

### Skills and MCP Tabs

- **Checked-first sorting:** Active items in the selected profile appear at the top (A to Z), followed by inactive items (A to Z).
- **Split detail inspector:** Cards display full, untruncated names. Clicking a card opens a right-side pane showing its description, `SKILL.md` preview, or masked MCP configuration while reflowing the grid.
- **Temporary Profile:** A dedicated slot at the top of both sidebars lets you apply ad-hoc skill or MCP combinations directly to disk without saving a profile file. You can promote a temporary selection into a saved profile at any time.
- **Profile merging and project export:** Combine two or more saved skill profiles into a new profile from the Skills sidebar, or export any profile or temporary selection to a project directory as `.agents/skills.json` (`include_only`) without changing your global skills folder.
- **Multi-client MCP auto-sync:** Toggle target clients (Gemini/Antigravity, Cursor, Claude Desktop, OpenCode, Codex, and Windsurf) in the MCP tab. Activating a profile, applying a temporary selection, or restoring a backup automatically syncs `mcpServers` to every selected client while preserving other client settings. Before overwriting a target client file, Agent Loadouts automatically imports any externally added MCP servers (such as `aws-mcp`) into `library.json` so they are never lost.
- **Editions and themes:** Switch between Dark and Light mode (persisted in `localStorage`). The Turkish edition includes a per-item `TR | EN` toggle inside the detail pane for checking technical terms. The English edition (`--edition en` or `agent-loadouts-en`) contains only English controls.
- **Applying changes in your AI client:** After switching a Skills profile, start a new conversation (or restart the client if the `/` autocomplete menu cached old entries). After switching an MCP profile, restart your AI client (or reload its MCP panel) so added or removed servers connect cleanly.

### Library, Curated Packs, and Backups Tab

Destructive actions are removed from profile views and isolated inside **Library & Edit**:

- **MCP Library:** Add servers (remote Streamable HTTP, local Stdio, or raw JSON), edit configurations, or remove servers from both the library and active config.
- **Skill Library:** Inspect or edit any `SKILL.md` file directly. Removing a skill moves its directory into `backups/deleted_skills/` with a timestamp instead of deleting it permanently.
- **Curated Packs:** Install upstream open-source skill suites (Blender, Unity, Superpowers, and Graphify) directly with **Install Now** (running only allowlisted `packs.json` commands with `shell=False`) or copy the install command.
- **Rollback History (Backups):** View the last 10 skill and MCP transition snapshots with timestamps and counts, and restore any snapshot in one click. Your current state is backed up again before restoration.

### Custom Directories

By default, Agent Loadouts manages `~/.gemini/config/skills/` and `~/.gemini/config/mcp_config.json`. To point it at another agent client (such as `~/.agents/skills` or `~/.cursor/mcp.json`), set these environment variables before launching:

```bash
SWITCH_UI_SKILLS_DIR=/path/to/active/skills
SWITCH_UI_MCP_CONFIG=/path/to/mcp_config.json
```

---

## Architecture

For readers interested in how Agent Loadouts operates under the hood:

### Module Structure

| Path | Role |
| --- | --- |
| `switch_ui/server.py` | Local `ThreadingHTTPServer`, REST API routes, request security checks, and CLI entry points. |
| `switch_ui/store.py` | File-system state manager for skills, vaults, MCP profiles, atomic JSON writes, backups, and secret masking. |
| `switch_ui/i18n.py` | Bilingual (EN/TR) catalog covering 77 curated open-source skills, 18 standard MCP servers, 13 profile templates, and 8 built-in categories. Unknown skill suites are auto-grouped by `SKILL.md` `category:` frontmatter or shared prefixes, and fall back to their frontmatter descriptions. |
| `switch_ui/packs.json` | Metadata and upstream install commands for curated skill packs. |
| `switch_ui/static/index.html` | Self-contained, offline single-page UI (vanilla HTML, CSS, and JS with zero build step). |
| `build_editions.py` | Packages standalone Turkish (`agent-loadouts-tr-v*.zip`) and English-only (`agent-loadouts-en-v*.zip`) release archives. |

### Storage and Safety Model

- **Skill switching:** Activating a profile moves unselected skill folders from `~/.gemini/config/skills/` into `~/.gemini/antigravity/skill-switcher/vault/` and moves selected folders back. Conflicting folders (present in both locations) are skipped and reported.
- **MCP switching:** Activating an MCP profile resolves each server name against the latest `profiles/library.json` entry so rotated tokens are not overwritten by older profile snapshots. Top-level keys outside `mcpServers` in `mcp_config.json` are preserved.
- **Atomic writes and rolling backups:** JSON writes go through temporary `.tmp` files before replacement. Each switch saves a microsecond-timestamped snapshot under `backups/` and retains the last 10 snapshots.
- **Encoding resilience:** JSON and `SKILL.md` readers handle UTF-8 with BOM (`utf-8-sig`), and malformed profile files are skipped without breaking the dashboard.

### Local Security Controls

- **Localhost binding and host checks:** The server binds strictly to `127.0.0.1` and rejects requests with non-local `Host`, `Origin`, or `Referer` headers (`HTTP 403`) to block DNS rebinding and cross-site requests.
- **CSRF protection:** All `POST` and `PUT` endpoints require `Content-Type: application/json` (`HTTP 415` otherwise).
- **Secret masking:** `GET /api/state` returns only masked MCP configurations. Secrets in `env`, `headers`, URL query parameters, and `args` are redacted. Raw server JSON is fetched on demand (`GET /api/mcp/servers/<name>`) only when editing in the Library tab.
- **Input and DOM safety:** Profile, skill, and server identifiers reject path traversal (`..` and path separators). Inline UI handlers escape HTML and JavaScript string contexts separately.

## Tests

```bash
python -m unittest discover -v
```

The test suite runs 21 automated tests against isolated temporary home directories, covering store operations, translation parity, automatic skill categorization, external MCP server harvesting, CSRF/DNS-rebinding defenses, secret masking, BOM files, corrupt profiles, rollback restoration, project export, allowlisted pack installation, and multi-client MCP sync.

## License

MIT. See [LICENSE](LICENSE).
