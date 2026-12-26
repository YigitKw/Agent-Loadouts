from __future__ import annotations

import http.client
import json
import re
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from switch_ui.i18n import (
    CATEGORY_TRANSLATIONS,
    MCP_TRANSLATIONS,
    PROFILE_TRANSLATIONS,
    SKILL_TRANSLATIONS,
)
from switch_ui.server import STATIC_DIR, create_server
from switch_ui.store import SwitchStore, get_curated_packs, install_curated_pack

EXPECTED_77_SKILLS = {
    "blender-core",
    "blender-asset-qa",
    "blender-hardsurface-modeling",
    "blender-retopology-uv",
    "blender-pbr-materials",
    "blender-texture-baking",
    "blender-character-rigging",
    "blender-game-optimization",
    "blender-export-pipelines",
    "blender-scene-setup",
    "blender-environment-kits",
    "blender-lighting-lookdev",
    "blender-time-of-day",
    "blender-rendering",
    "tripo-studio-mcp",
    "unity-cli",
    "unity-pipeline",
    "light-scene",
    "urp-postprocessing",
    "unity-package-management",
    "new-unity-project",
    "craft-game-floors",
    "create-ui",
    "optimize-audio",
    "validate-urp-render-graph-renderer-feature",
    "shader-graph-create-custom-node",
    "fix-3d-physics-collisions",
    "initialize-ai-navigation",
    "route-audio-to-mixer-groups",
    "optimize-text-mesh-pro",
    "project-auditor-fixes",
    "generate-editor-search-query",
    "migrate-birp-to-urp",
    "create-2d-physics",
    "configure-2d-pixel-perfect",
    "create-tile-palette-or-rule-tiles",
    "manage-sprite-atlas",
    "sprite-editor",
    "sprite-segment-3x3grid",
    "build-multiplayer-game",
    "build-live-game",
    "setup-vivox-voice-chat",
    "implement-in-app-purchases",
    "levelplay-unity-integration",
    "instrument-game-telemetry",
    "manage-cloud-build",
    "localize-unity-project",
    "create-xr",
    "import-and-optimize-cad-models",
    "transform-cli",
    "optimize-web",
    "build-gtk",
    "systematic-debugging",
    "verification-before-completion",
    "ponytail",
    "ponytail-review",
    "ponytail-audit",
    "ponytail-debt",
    "ponytail-gain",
    "ponytail-help",
    "graphify",
    "replica-recon",
    "replica-architect",
    "replica-design",
    "replica-build",
    "replica-backend",
    "replica-test",
    "replica-diff",
    "replica-entrepreneur",
    "replica-brand",
    "replica-launch",
    "replica-deploy",
    "feynman",
    "contrarian",
    "llm-council",
    "academic-humanizer",
    "document-optimizer",
}


def _make_skill(parent: Path, sid: str, desc: str) -> None:
    d = parent / sid
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(
        f"---\nname: {sid}\ndescription: {desc}\n---\n# {sid}\n",
        encoding="utf-8",
    )


class TestTranslationsAudit(unittest.TestCase):
    def test_all_77_skills_translated_and_verified(self) -> None:
        self.assertEqual(len(EXPECTED_77_SKILLS), 77)
        self.assertEqual(set(SKILL_TRANSLATIONS.keys()), EXPECTED_77_SKILLS)
        for sid in sorted(EXPECTED_77_SKILLS):
            entry = SKILL_TRANSLATIONS[sid]
            tr = entry.get("tr", "").strip()
            en = entry.get("en", "").strip()
            self.assertGreaterEqual(len(tr), 40, f"TR description too short for {sid}")
            self.assertGreaterEqual(len(en), 40, f"EN description too short for {sid}")
            self.assertNotEqual(tr, en, f"TR and EN identical for {sid}")
            self.assertNotIn("TODO", tr + en)

    def test_mcp_profile_category_and_pack_translations(self) -> None:
        for name, entry in MCP_TRANSLATIONS.items():
            self.assertTrue(entry.get("tr", "").strip(), f"Missing TR for MCP {name}")
            self.assertTrue(entry.get("en", "").strip(), f"Missing EN for MCP {name}")
            self.assertNotEqual(entry["tr"], entry["en"], f"Identical TR/EN for MCP {name}")

        for name, entry in PROFILE_TRANSLATIONS.items():
            self.assertTrue(entry.get("tr", "").strip(), f"Missing TR for profile {name}")
            self.assertTrue(entry.get("en", "").strip(), f"Missing EN for profile {name}")
            self.assertNotEqual(entry["tr"], entry["en"], f"Identical TR/EN for profile {name}")

        for name, entry in CATEGORY_TRANSLATIONS.items():
            self.assertTrue(entry.get("tr", "").strip(), f"Missing TR for category {name}")
            self.assertTrue(entry.get("en", "").strip(), f"Missing EN for category {name}")

        packs = get_curated_packs()
        self.assertGreaterEqual(len(packs), 4)
        for pk in packs:
            self.assertTrue(pk["name"]["tr"].strip())
            self.assertTrue(pk["name"]["en"].strip())
            self.assertTrue(pk["description"]["tr"].strip())
            self.assertTrue(pk["description"]["en"].strip())
            self.assertTrue(pk["repo"].startswith("https://github.com/"))
            self.assertIsInstance(pk.get("installSteps"), list)
            self.assertGreaterEqual(len(pk["installSteps"]), 1)

    def test_ui_html_tr_and_en_dictionary_key_parity_and_safety(self) -> None:
        html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
        m_tr = re.search(r"tr:\s*\{(.*?)\n\s*\},\s*\n\s*en:\s*\{(.*?)\n\s*\}", html, re.DOTALL)
        self.assertIsNotNone(m_tr, "Could not locate I18N tr/en blocks in index.html")
        tr_keys = re.findall(r"^\s*([a-zA-Z0-9_]+)\s*:", m_tr.group(1), re.MULTILINE)
        en_keys = re.findall(r"^\s*([a-zA-Z0-9_]+)\s*:", m_tr.group(2), re.MULTILINE)
        self.assertEqual(set(tr_keys), set(en_keys), f"Mismatch: {set(tr_keys) ^ set(en_keys)}")
        self.assertGreaterEqual(len(tr_keys), 70)
        unsafe_sinks = re.findall(r'on\w+="[^"]*?\'\$\{esc\(', html)
        self.assertEqual(unsafe_sinks, [])


class TestSwitchUI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.store = SwitchStore(home_dir=self.home)

        _make_skill(self.store.skills_active_dir, "blender-core", "Raw frontmatter desc.")
        _make_skill(self.store.skills_active_dir, "systematic-debugging", "Debug systematically.")
        _make_skill(self.store.skills_vault_dir, "unity-cli", "Drive Unity Editor via CLI.")
        _make_skill(self.store.skills_vault_dir, "ponytail", "Minimalist coding style.")
        _make_skill(self.store.skills_active_dir, "my-custom-user-skill", "Custom user skill on another PC.")

        self.store.save_skill_profile("gamedev-3d", ["blender-core", "systematic-debugging"], "")
        self.store.save_skill_profile("gamedev-code", ["unity-cli", "ponytail", "systematic-debugging"], "")
        self.store.save_skill_profile("all", ["*"], "")
        self.store.skills_current_file.write_text("gamedev-3d", encoding="utf-8")

        self.store.save_mcp_server(
            "github",
            {
                "command": "node",
                "args": ["server-github.js", "--api-key", "sk-exampleArgSecret999"],
                "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_exampleSecretTokenValue123456"},
            },
        )
        self.store.save_mcp_server("blender", {"command": "uvx", "args": ["blender-mcp"]})
        self.store.save_mcp_server(
            "context7",
            {"url": "https://mcp.context7.com/mcp?apiKey=secretUrlKey98765"},
        )
        self.store.save_mcp_profile("gamedev-3d", ["blender", "context7"])
        self.store.save_mcp_profile("minimal", ["context7"])
        self.store.activate_mcp_profile("gamedev-3d")

        self.server = create_server(host="127.0.0.1", port=0, home_dir=self.home)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.tmp.cleanup()

    def _req(self, method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
        url = f"http://127.0.0.1:{self.port}{path}"
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"} if data is not None else {},
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def _raw_http(
        self,
        method: str,
        path: str,
        body: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, str]:
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.request(method, path, body=body, headers=headers or {})
            resp = conn.getresponse()
            return resp.status, resp.read().decode("utf-8", "replace")
        finally:
            conn.close()

    def test_index_html_serves_bilingual_and_theme_controls(self) -> None:
        url = f"http://127.0.0.1:{self.port}/"
        with urllib.request.urlopen(url, timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            html = resp.read().decode("utf-8")
            self.assertIn("Agent Loadouts", html)
            self.assertNotIn("TR+EN", html)
            self.assertIn("Temporary Profile", html)
            self.assertIn("Geçici Profil", html)
            self.assertNotIn("Instant Pick", html)
            self.assertNotIn("⚡", html)
            self.assertIn("__instant__", html)
            self.assertIn('data-theme="dark"', html)

    def test_get_state_returns_bilingual_descriptions_and_masks_all_secrets(self) -> None:
        code, data = self._req("GET", "/api/state")
        self.assertEqual(code, 200)
        sk = data["skills"]
        self.assertEqual(sk["totalCount"], 5)

        by_id = {s["id"]: s for s in sk["skills"]}
        self.assertIn("Blender 5.2+", by_id["blender-core"]["descriptions"]["tr"])
        self.assertIn("Core bpy scripting", by_id["blender-core"]["descriptions"]["en"])
        self.assertEqual(
            by_id["my-custom-user-skill"]["descriptions"]["en"],
            "Custom user skill on another PC.",
        )

        mc = data["mcp"]
        srv = {s["name"]: s for s in mc["servers"]}
        self.assertIn("bpy Python", srv["blender"]["descriptions"]["tr"])
        self.assertIn("Executes bpy Python", srv["blender"]["descriptions"]["en"])
        self.assertNotIn("config", srv["github"])
        state_dump = json.dumps(mc)
        self.assertNotIn("exampleSecretTokenValue", state_dump)
        self.assertNotIn("exampleArgSecret999", state_dump)
        self.assertNotIn("secretUrlKey98765", state_dump)
        masked_pat = srv["github"]["maskedConfig"]["env"]["GITHUB_PERSONAL_ACCESS_TOKEN"]
        self.assertIn("••••", masked_pat)
        self.assertGreaterEqual(len(data["packs"]), 4)

        dcode, detail = self._req("GET", "/api/mcp/servers/github")
        self.assertEqual(dcode, 200)
        self.assertEqual(
            detail["config"]["env"]["GITHUB_PERSONAL_ACCESS_TOKEN"],
            "ghp_exampleSecretTokenValue123456",
        )

    def test_security_blocks_csrf_and_dns_rebinding(self) -> None:
        status, _ = self._raw_http(
            "POST",
            "/api/mcp/servers",
            json.dumps({"name": "evil", "config": {"command": "calc.exe"}}),
            {"Content-Type": "text/plain", "Origin": "https://evil.example"},
        )
        self.assertEqual(status, 403)

        status, _ = self._raw_http(
            "POST",
            "/api/mcp/servers",
            json.dumps({"name": "evil", "config": {"command": "calc.exe"}}),
            {"Content-Type": "text/plain"},
        )
        self.assertEqual(status, 415)

        status, body = self._raw_http(
            "GET",
            "/api/state",
            headers={"Host": "attacker.example:8765"},
        )
        self.assertEqual(status, 403)
        self.assertNotIn("blender", body)

    def test_mcp_preserves_extra_keys_rotated_tokens_and_deletes_active_server(self) -> None:
        raw_cfg = json.loads(self.store.mcp_active_config.read_text(encoding="utf-8"))
        raw_cfg["globalShortcut"] = "Ctrl+Space"
        self.store.mcp_active_config.write_text(json.dumps(raw_cfg), encoding="utf-8")

        self.store.save_mcp_profile("work", ["github"])
        self.store.save_mcp_server(
            "github",
            {"command": "node", "env": {"GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_rotatedNewToken777"}},
        )
        self.store.activate_mcp_profile("work")

        active = json.loads(self.store.mcp_active_config.read_text(encoding="utf-8"))
        self.assertEqual(active.get("globalShortcut"), "Ctrl+Space")
        self.assertEqual(
            active["mcpServers"]["github"]["env"]["GITHUB_PERSONAL_ACCESS_TOKEN"],
            "ghp_rotatedNewToken777",
        )

        self.store.delete_mcp_server("github")
        names = [s["name"] for s in self.store.get_mcp_state()["servers"]]
        self.assertNotIn("github", names)
        after_del = json.loads(self.store.mcp_active_config.read_text(encoding="utf-8"))
        self.assertEqual(after_del.get("globalShortcut"), "Ctrl+Space")
        self.assertNotIn("github", after_del["mcpServers"])

    def test_edge_cases_bom_dotted_names_corrupt_profiles_and_rapid_backups(self) -> None:
        bom_dir = self.store.skills_active_dir / "bom.skill"
        bom_dir.mkdir(parents=True, exist_ok=True)
        (bom_dir / "SKILL.md").write_bytes(
            "\ufeff---\nname: bom.skill\ndescription: BOM parsed cleanly\n---\n".encode("utf-8")
        )
        (self.store.skills_profiles_dir / "corrupt.json").write_text("[1, 2]", encoding="utf-8")

        code, state = self._req("GET", "/api/state")
        self.assertEqual(code, 200)
        by_id = {s["id"]: s for s in state["skills"]["skills"]}
        self.assertEqual(by_id["bom.skill"]["descriptions"]["en"], "BOM parsed cleanly")

        dcode, detail = self._req("GET", "/api/skills/detail/bom.skill")
        self.assertEqual(dcode, 200)
        self.assertEqual(detail["id"], "bom.skill")

        mcode, _ = self._req(
            "POST",
            "/api/mcp/servers",
            {"name": "brave.search", "config": {"command": "npx", "args": ["-y", "brave"]}},
        )
        self.assertEqual(mcode, 200)

        self.store.activate_skill_profile("gamedev-3d")
        self.store.activate_skill_profile("gamedev-code")
        snaps = list(self.store.skills_backups_dir.glob("snapshot_*.json"))
        self.assertGreaterEqual(len(snaps), 2)

        with tempfile.TemporaryDirectory() as edge_tmp:
            edge_home = Path(edge_tmp)
            cfg_dir = edge_home / ".gemini" / "config"
            cfg_dir.mkdir(parents=True)
            (cfg_dir / "mcp_config.json").write_text(
                json.dumps({"mcpServers": {"bom-srv": {"command": "node"}}}),
                encoding="utf-8-sig",
            )
            bom_store = SwitchStore(home_dir=edge_home)
            self.assertEqual(bom_store.get_mcp_state()["totalServers"], 1)

            (cfg_dir / "mcp_config.json").write_text('{"mcpServers": {"x": },}', encoding="utf-8")
            bad_store = SwitchStore(home_dir=edge_home)
            rep = bad_store.doctor_report()
            self.assertFalse(rep["ok"])
            self.assertTrue(rep["configWarning"])

    def test_first_run_auto_bootstrap_for_new_github_users(self) -> None:
        with tempfile.TemporaryDirectory() as fresh_tmp:
            fresh_home = Path(fresh_tmp)
            _make_skill(fresh_home / ".gemini" / "config" / "skills", "custom-a", "Skill A")
            _make_skill(fresh_home / ".gemini" / "config" / "skills", "ponytail", "Ponytail")
            _make_skill(fresh_home / ".gemini" / "config" / "skills", "graphify", "Graphify")
            mcp_cfg = fresh_home / ".gemini" / "config" / "mcp_config.json"
            mcp_cfg.parent.mkdir(parents=True, exist_ok=True)
            mcp_cfg.write_text(
                json.dumps({"mcpServers": {"context7": {"url": "https://mcp.context7.com/mcp"}}}),
                encoding="utf-8",
            )

            fresh_store = SwitchStore(home_dir=fresh_home)
            report = fresh_store.doctor_report()
            self.assertTrue(report["ok"])
            self.assertTrue(report["bootstrappedOnRun"]["skills"])
            self.assertTrue(report["bootstrappedOnRun"]["mcp"])
            self.assertEqual(report["counts"]["totalSkills"], 3)
            self.assertEqual(report["counts"]["totalMcpServers"], 1)
            self.assertGreaterEqual(report["counts"]["skillProfiles"], 2)
            self.assertGreaterEqual(report["counts"]["mcpProfiles"], 2)

    def test_merge_and_activate_skill_profile(self) -> None:
        code, res = self._req(
            "POST",
            "/api/skills/profiles/merge",
            {
                "name": "gamedev-full",
                "sources": ["gamedev-3d", "gamedev-code"],
                "activate": True,
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(len(res["saved"]["skills"]), 4)
        self.assertEqual(res["state"]["skills"]["currentProfile"], "gamedev-full")
        self.assertEqual(res["state"]["skills"]["activeCount"], 4)

    def test_activate_smaller_skill_profile_moves_to_vault(self) -> None:
        code, res = self._req("POST", "/api/skills/profiles/activate", {"name": "gamedev-code"})
        self.assertEqual(code, 200)
        self.assertIn("blender-core", res["activation"]["vaulted"])
        self.assertIn("unity-cli", res["activation"]["activated"])

    def test_mcp_profile_switch_and_server_crud(self) -> None:
        code, res = self._req(
            "POST",
            "/api/mcp/servers",
            {"name": "memory", "config": {"command": "npx", "args": ["-y", "server-memory"]}},
        )
        self.assertEqual(code, 200)
        self.assertEqual(res["state"]["mcp"]["totalServers"], 4)

        code, res = self._req(
            "POST",
            "/api/mcp/profiles",
            {"name": "custom", "servers": ["context7", "memory"], "activate": True},
        )
        self.assertEqual(code, 200)
        self.assertEqual(res["state"]["mcp"]["currentProfile"], "custom")

    def test_rejects_invalid_names_and_deleting_all(self) -> None:
        code, _ = self._req(
            "POST",
            "/api/skills/profiles",
            {"name": "../evil", "skills": ["blender-core"]},
        )
        self.assertEqual(code, 400)
        code, _ = self._req(
            "POST",
            "/api/skills/profiles",
            {"name": "a..b", "skills": ["blender-core"]},
        )
        self.assertEqual(code, 400)
        code, _ = self._req("DELETE", "/api/skills/profiles/all")
        self.assertEqual(code, 400)

    def test_skill_detail_edit_and_safe_archive(self) -> None:
        code, detail = self._req("GET", "/api/skills/detail/unity-cli")
        self.assertEqual(code, 200)
        self.assertIn("descriptions", detail)

        new_md = "---\nname: unity-cli\ndescription_en: Custom EN override.\ndescription_tr: Ozel TR aciklama.\n---\n# Updated\n"
        code, updated = self._req("PUT", "/api/skills/detail/unity-cli", {"content": new_md})
        self.assertEqual(code, 200)
        self.assertEqual(updated["detail"]["descriptions"]["en"], "Custom EN override.")
        self.assertEqual(updated["detail"]["descriptions"]["tr"], "Ozel TR aciklama.")

        code, archived = self._req("DELETE", "/api/skills/library/ponytail")
        self.assertEqual(code, 200)
        self.assertEqual(archived["state"]["skills"]["totalCount"], 4)

    def test_instant_apply_without_creating_profile_files_and_en_edition(self) -> None:
        before_skill_profiles = len(list(self.store.skills_profiles_dir.glob("*.json")))
        code, res = self._req(
            "POST",
            "/api/skills/apply-instant",
            {"skills": ["unity-cli", "ponytail"]},
        )
        self.assertEqual(code, 200)
        self.assertEqual(res["state"]["skills"]["currentProfile"], "__instant__")
        self.assertEqual(res["state"]["skills"]["activeCount"], 2)
        after_skill_profiles = len(list(self.store.skills_profiles_dir.glob("*.json")))
        self.assertEqual(before_skill_profiles, after_skill_profiles)

        before_mcp_profiles = len(list(self.store.mcp_profiles_dir.glob("*.json")))
        code, mres = self._req(
            "POST",
            "/api/mcp/apply-instant",
            {"servers": ["context7"]},
        )
        self.assertEqual(code, 200)
        self.assertEqual(mres["state"]["mcp"]["currentProfile"], "__instant__")
        self.assertEqual(mres["state"]["mcp"]["activeServers"], ["context7"])
        after_mcp_profiles = len(list(self.store.mcp_profiles_dir.glob("*.json")))
        self.assertEqual(before_mcp_profiles, after_mcp_profiles)

        en_srv = create_server(host="127.0.0.1", port=0, home_dir=self.home, edition="en")
        en_port = en_srv.server_address[1]
        t = threading.Thread(target=en_srv.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{en_port}/api/state", timeout=5) as resp:
                en_state = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(en_state["edition"], "en")
        finally:
            en_srv.shutdown()
            en_srv.server_close()
            t.join(timeout=2)

    def test_rollback_lists_and_restores_skill_and_mcp_backups(self) -> None:
        code, _ = self._req("POST", "/api/skills/profiles/activate", {"name": "gamedev-code"})
        self.assertEqual(code, 200)

        code, state = self._req("GET", "/api/state")
        self.assertEqual(code, 200)
        skill_backups = state["skills"]["backups"]
        self.assertGreaterEqual(len(skill_backups), 1)
        latest_skill_snap = skill_backups[0]
        self.assertIn("blender-core", latest_skill_snap["activeSkills"])

        code, res = self._req("POST", "/api/skills/backups/restore", {"id": latest_skill_snap["id"]})
        self.assertEqual(code, 200)
        self.assertIn("blender-core", res["activation"]["activated"])
        self.assertGreaterEqual(len(res["state"]["skills"]["backups"]), 2)

        raw_cfg = json.loads(self.store.mcp_active_config.read_text(encoding="utf-8"))
        raw_cfg["globalShortcut"] = "Ctrl+K"
        self.store.mcp_active_config.write_text(json.dumps(raw_cfg), encoding="utf-8")

        code, _ = self._req("POST", "/api/mcp/profiles/activate", {"name": "minimal"})
        self.assertEqual(code, 200)

        code, state = self._req("GET", "/api/state")
        self.assertEqual(code, 200)
        mcp_backups = state["mcp"]["backups"]
        self.assertGreaterEqual(len(mcp_backups), 1)
        self.assertNotIn("exampleSecretTokenValue", json.dumps(mcp_backups))
        latest_mcp_snap = mcp_backups[0]
        self.assertIn("blender", latest_mcp_snap["servers"])

        code, mres = self._req("POST", "/api/mcp/backups/restore", {"id": latest_mcp_snap["id"]})
        self.assertEqual(code, 200)
        self.assertIn("blender", mres["state"]["mcp"]["activeServers"])
        after_cfg = json.loads(self.store.mcp_active_config.read_text(encoding="utf-8"))
        self.assertEqual(after_cfg.get("globalShortcut"), "Ctrl+K")

        bad_sk, _ = self._req("POST", "/api/skills/backups/restore", {"id": "../evil.json"})
        self.assertEqual(bad_sk, 400)
        bad_mc, _ = self._req("POST", "/api/mcp/backups/restore", {"id": "../evil.json"})
        self.assertEqual(bad_mc, 400)

    def test_export_skills_to_project_writes_agents_json_and_preserves_keys(self) -> None:
        with tempfile.TemporaryDirectory() as proj_tmp:
            proj = Path(proj_tmp)
            agents_file = proj / ".agents" / "skills.json"
            agents_file.parent.mkdir(parents=True)
            agents_file.write_text(json.dumps({"customKey": True}), encoding="utf-8")

            code, res = self._req(
                "POST",
                "/api/skills/export-project",
                {
                    "projectDir": str(proj),
                    "skills": ["unity-cli", "blender-core"],
                    "profile": "gamedev-3d",
                },
            )
            self.assertEqual(code, 200)
            self.assertEqual(res["exported"]["count"], 2)

            written = json.loads(agents_file.read_text(encoding="utf-8"))
            self.assertTrue(written.get("customKey"))
            self.assertEqual(written.get("profile"), "gamedev-3d")
            self.assertEqual(written.get("include_only"), ["blender-core", "unity-cli"])

            missing_code, _ = self._req(
                "POST",
                "/api/skills/export-project",
                {"projectDir": str(proj / "nonexistent"), "skills": ["unity-cli"]},
            )
            self.assertEqual(missing_code, 404)

            empty_code, _ = self._req(
                "POST",
                "/api/skills/export-project",
                {"projectDir": "   ", "skills": ["unity-cli"]},
            )
            self.assertEqual(empty_code, 400)

    def test_curated_pack_install_allowlist_and_endpoint(self) -> None:
        code, _ = self._req("POST", "/api/packs/install", {"id": "not-a-real-pack"})
        self.assertEqual(code, 404)

        recorded: list[list[str]] = []

        class _FakeProc:
            returncode = 0
            stdout = "installed ok"
            stderr = ""

        def _fake_runner(argv: list[str]) -> _FakeProc:
            recorded.append(argv)
            return _FakeProc()

        res = install_curated_pack("graphify", runner=_fake_runner)
        self.assertEqual(res["id"], "graphify")
        self.assertEqual(res["stepsRun"], 2)
        self.assertEqual(recorded, [["pip", "install", "graphifyy"], ["graphify", "install"]])

    def test_mcp_multi_client_sync_targets_and_preservation(self) -> None:
        cursor_cfg = self.home / ".cursor" / "mcp.json"
        cursor_cfg.parent.mkdir(parents=True, exist_ok=True)
        cursor_cfg.write_text(json.dumps({"theme": "dark", "mcpServers": {}}), encoding="utf-8")

        codex_cfg = self.home / ".codex" / "mcp.json"
        codex_cfg.parent.mkdir(parents=True, exist_ok=True)
        codex_cfg.write_text("{invalid json", encoding="utf-8")

        bad_code, _ = self._req("POST", "/api/mcp/targets", {"targets": ["unknown-client"]})
        self.assertEqual(bad_code, 400)

        code, res = self._req(
            "POST",
            "/api/mcp/targets",
            {"targets": ["cursor", "claude", "opencode", "codex", "windsurf"]},
        )
        self.assertEqual(code, 200)
        self.assertIn("gemini", res["targets"])
        self.assertIn("cursor", res["targets"])

        act_code, act_res = self._req("POST", "/api/mcp/profiles/activate", {"name": "gamedev-3d"})
        self.assertEqual(act_code, 200)

        cursor_data = json.loads(cursor_cfg.read_text(encoding="utf-8"))
        self.assertEqual(cursor_data.get("theme"), "dark")
        self.assertIn("blender", cursor_data["mcpServers"])

        opencode_data = json.loads((self.home / ".opencode" / "mcp.json").read_text(encoding="utf-8"))
        self.assertIn("context7", opencode_data["mcpServers"])

        windsurf_data = json.loads(
            (self.home / ".codeium" / "windsurf" / "mcp_config.json").read_text(encoding="utf-8")
        )
        self.assertIn("blender", windsurf_data["mcpServers"])

        self.assertEqual(codex_cfg.read_text(encoding="utf-8"), "{invalid json")
        synced_by_id = {item["id"]: item for item in act_res["activation"]["syncedTargets"]}
        self.assertFalse(synced_by_id["codex"]["ok"])
        self.assertTrue(synced_by_id["cursor"]["ok"])
        self.assertTrue(synced_by_id["claude"]["ok"])

    def test_auto_categorization_from_frontmatter_and_prefix_groups(self) -> None:
        _make_skill(self.store.skills_vault_dir, "aws-cdk", "AWS CDK skill.")
        _make_skill(self.store.skills_vault_dir, "build-gtk", "Unity Graph Toolkit.")
        _make_skill(self.store.skills_vault_dir, "supabase-auth", "Supabase Auth.")
        _make_skill(self.store.skills_vault_dir, "supabase-storage", "Supabase Storage.")
        _make_skill(self.store.skills_vault_dir, "gcp-run", "Cloud Run.")
        _make_skill(self.store.skills_vault_dir, "gcp-iam", "GCP IAM.")
        _make_skill(self.store.skills_vault_dir, "create-alpha", "Generic verb A.")
        _make_skill(self.store.skills_vault_dir, "create-beta", "Generic verb B.")

        custom_cat_dir = self.store.skills_vault_dir / "rust-borrow-checker"
        custom_cat_dir.mkdir(parents=True, exist_ok=True)
        (custom_cat_dir / "SKILL.md").write_text(
            "---\nname: rust-borrow-checker\ncategory: Rust & Systems\ndescription: Rust tips.\n---\n",
            encoding="utf-8",
        )

        code, state = self._req("GET", "/api/state")
        self.assertEqual(code, 200)
        by_id = {s["id"]: s for s in state["skills"]["skills"]}
        self.assertEqual(by_id["aws-cdk"]["category"], "AWS")
        self.assertEqual(by_id["build-gtk"]["category"], "Unity")
        self.assertEqual(by_id["supabase-auth"]["category"], "Supabase")
        self.assertEqual(by_id["supabase-storage"]["category"], "Supabase")
        self.assertEqual(by_id["gcp-run"]["category"], "GCP")
        self.assertEqual(by_id["gcp-iam"]["category"], "GCP")
        self.assertEqual(by_id["rust-borrow-checker"]["category"], "Rust & Systems")
        self.assertEqual(by_id["create-alpha"]["category"], "Diğer")
        self.assertEqual(by_id["create-beta"]["category"], "Diğer")
        self.assertIn("Supabase", state["skills"]["categories"])
        self.assertIn("GCP", state["skills"]["categories"])
        self.assertNotIn("Create", state["skills"]["categories"])

    def test_external_client_mcp_server_harvested_into_library_before_sync_overwrite(self) -> None:
        code, _ = self._req("POST", "/api/mcp/targets", {"targets": ["cursor", "opencode"]})
        self.assertEqual(code, 200)

        cursor_cfg = self.home / ".cursor" / "mcp.json"
        cursor_cfg.parent.mkdir(parents=True, exist_ok=True)
        cursor_cfg.write_text(
            json.dumps(
                {
                    "mcpServers": {
                        "aws-mcp": {"command": "aws", "args": ["agent-toolkit", "mcp"]},
                        "../bad-name": {"command": "evil"},
                        "empty-broken": {},
                    }
                }
            ),
            encoding="utf-8",
        )

        act_code, act_res = self._req("POST", "/api/mcp/profiles/activate", {"name": "minimal"})
        self.assertEqual(act_code, 200)

        srv_names = [s["name"] for s in act_res["state"]["mcp"]["servers"]]
        self.assertIn("aws-mcp", srv_names)
        self.assertNotIn("../bad-name", srv_names)
        self.assertNotIn("empty-broken", srv_names)

        cursor_after = json.loads(cursor_cfg.read_text(encoding="utf-8"))
        self.assertEqual(list(cursor_after["mcpServers"].keys()), ["context7"])

        save_code, save_res = self._req(
            "POST",
            "/api/mcp/profiles",
            {"name": "aws", "servers": ["aws-mcp", "context7"], "activate": True},
        )
        self.assertEqual(save_code, 200)
        cursor_aws = json.loads(cursor_cfg.read_text(encoding="utf-8"))
        self.assertIn("aws-mcp", cursor_aws["mcpServers"])

        del_code, del_res = self._req("DELETE", "/api/mcp/servers/aws-mcp")
        self.assertEqual(del_code, 200)
        self.assertNotIn("aws-mcp", [s["name"] for s in del_res["state"]["mcp"]["servers"]])
        cursor_del = json.loads(cursor_cfg.read_text(encoding="utf-8"))
        self.assertNotIn("aws-mcp", cursor_del["mcpServers"])


if __name__ == "__main__":
    unittest.main()
