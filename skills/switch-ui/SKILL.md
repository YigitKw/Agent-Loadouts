---
name: agent-loadouts
description: Launches and diagnoses Agent Loadouts, a local web dashboard for switching, merging, and editing AI Agent Skill profiles and MCP server profiles. Use when the user asks to open Agent Loadouts, inspect installed skill/MCP profile counts, or list curated skill packs.
---

# Agent Loadouts Skill

`agent-loadouts` is a zero-dependency Python local web dashboard (`127.0.0.1`) that manages active vs. vaulted Agent Skills and MCP server profiles.

## Commands

1. **Verify installation & auto-bootstrap starter profiles (non-destructive):**
   ```bash
   agent-loadouts --doctor
   ```
   On first run, `--doctor` snapshots the user's currently installed skills and MCP servers into starter profiles (`default`, `all`, `minimal`) without removing or overwriting their active setup.

2. **List curated upstream skill packs:**
   ```bash
   agent-loadouts --list-packs
   ```

3. **Launch the local web dashboard:**
   ```bash
   agent-loadouts
   ```
   Opens `http://127.0.0.1:8765` in the user's browser (`--port <PORT>` to customize, `--no-open` for headless startup).
