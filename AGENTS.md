# AGENTS.md — AI Agent Installation & Setup Runbook

If a user downloaded or cloned this repository and asked you (an AI coding agent such as Antigravity, Claude Code, Cursor, Codex, or Gemini CLI) to **"install Agent Loadouts"** or **"set this up on my computer"**, follow these exact steps.

## 1. Prerequisites
- Python **3.10+** (standard library only — **zero third-party pip dependencies** are required).

## 2. Install the `agent-loadouts` CLI
Run **one** of the following commands from the repository root depending on what package tool is available on the user's system:

- **Option A (`pipx` — clean isolated CLI install):**
  ```bash
  pipx install .
  ```
- **Option B (`uv` — fast isolated CLI install):**
  ```bash
  uv tool install .
  ```
- **Option C (Standard `pip` editable install — works everywhere, offline-friendly):**
  ```bash
  python -m pip install --no-deps --no-build-isolation -e .
  ```
  *(On macOS/Linux where `python3` is the binary name, use `python3 -m pip install --user --no-deps --no-build-isolation -e .` or a virtualenv.)*

## 3. Run First-Time Auto-Discovery & Verification
Execute:
```bash
agent-loadouts --doctor
```
What `--doctor` does automatically and safely:
1. Scans the user's active skills folder (defaults to `~/.gemini/config/skills/`) and vault (`~/.gemini/antigravity/skill-switcher/vault/`).
2. If the user has never used `skill-switch` before, it **non-destructively** creates a `default` profile matching their currently installed skills plus an `all` (`*`) profile.
3. Scans `~/.gemini/config/mcp_config.json`. If `~/.gemini/config/profiles/library.json` does not exist yet, it imports their existing MCP servers into `library.json` and creates `default` and `minimal` MCP profiles without modifying `mcp_config.json`.
4. Outputs a JSON report with `ok: true`, paths, and counts.

### Custom Paths for Non-Gemini / Other Agent Clients
If the user stores their skills or MCP config in a custom directory (for example `~/.agents/skills`, `~/.claude/skills`, or `~/.cursor/mcp.json`), set these optional environment variables before running `agent-loadouts`:
- `SWITCH_UI_SKILLS_DIR=/path/to/active/skills`
- `SWITCH_UI_MCP_CONFIG=/path/to/mcp_config.json`

## 4. Launch or Create a Shortcut (Optional)
- To start the web UI immediately:
  ```bash
  agent-loadouts
  ```
- **Windows launcher:** `Launch-SwitchUI.bat` is included at the repository root. You can create a Desktop `.lnk` shortcut pointing to `Launch-SwitchUI.bat` if the user asks for a desktop icon.
- **macOS / Linux launcher:** `launch-switch-ui.sh` is included at the repository root (`chmod +x launch-switch-ui.sh`).

## 5. Run Automated Tests (Optional Verification)
```bash
python -m unittest discover -v
```
