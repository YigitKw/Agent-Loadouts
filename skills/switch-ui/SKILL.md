---
name: switch-ui
description: Launches and diagnoses Switch UI, a local web dashboard for switching, merging, and editing AI Agent Skill profiles and MCP server profiles. Use when the user asks to open Switch UI, inspect installed skill/MCP profile counts, or list curated skill packs.
---

# Switch UI Skill

`switch-ui` is a zero-dependency Python local web dashboard (`127.0.0.1`) that manages active vs. vaulted Agent Skills and MCP server profiles.

## Commands

1. **Verify installation & auto-bootstrap starter profiles (non-destructive):**
   ```bash
   switch-ui --doctor
   ```
   On first run, `--doctor` snapshots the user's currently installed skills and MCP servers into starter profiles (`default`, `all`, `minimal`) without removing or overwriting their active setup.

2. **List curated upstream skill packs:**
   ```bash
   switch-ui --list-packs
   ```

3. **Launch the local web dashboard:**
   ```bash
   switch-ui
   ```
   Opens `http://127.0.0.1:8765` in the user's browser (`--port <PORT>` to customize, `--no-open` for headless startup).
