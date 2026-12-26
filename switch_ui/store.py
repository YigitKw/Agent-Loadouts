from __future__ import annotations

import json
import os
import platform
import re
import shutil
import subprocess
import sys
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import Any

from .i18n import (
    CATEGORY_TRANSLATIONS,
    MCP_TRANSLATIONS,
    PROFILE_TRANSLATIONS,
    SKILL_TRANSLATIONS,
)

NAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,48}$")
SKILL_BACKUP_RE = re.compile(r"^snapshot_[0-9_]+\.json$")
MCP_BACKUP_RE = re.compile(r"^mcp_config_[0-9_]+\.json$")
INSTANT_PROFILE_ID = "__instant__"
SECRET_KEY_HINTS = ("token", "key", "secret", "password", "passwd", "auth", "credential", "pat")
SECRET_VALUE_PREFIXES = ("ghp_", "github_pat_", "sk-", "aiza", "xox")
MAX_BACKUPS = 10
PACKS_FILE = Path(__file__).resolve().parent / "packs.json"
GENERIC_SKILL_PREFIXES = frozenset(
    {
        "add",
        "build",
        "configure",
        "create",
        "custom",
        "export",
        "fix",
        "generate",
        "get",
        "import",
        "make",
        "manage",
        "my",
        "new",
        "optimize",
        "run",
        "set",
        "setup",
        "test",
        "update",
        "use",
    }
)
MCP_CLIENT_LABELS: dict[str, str] = {
    "gemini": "Gemini / Antigravity",
    "cursor": "Cursor",
    "claude": "Claude Desktop",
    "opencode": "OpenCode",
    "codex": "Codex",
    "windsurf": "Windsurf",
}

PRESET_SKILL_LISTS: dict[str, list[str]] = {
    "gamedev-3d": [
        "unity-cli",
        "unity-pipeline",
        "light-scene",
        "urp-postprocessing",
        "tripo-studio-mcp",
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
        "systematic-debugging",
        "verification-before-completion",
    ],
    "gamedev-code": [
        "unity-cli",
        "unity-pipeline",
        "unity-package-management",
        "new-unity-project",
        "craft-game-floors",
        "create-ui",
        "light-scene",
        "urp-postprocessing",
        "validate-urp-render-graph-renderer-feature",
        "shader-graph-create-custom-node",
        "fix-3d-physics-collisions",
        "initialize-ai-navigation",
        "optimize-audio",
        "route-audio-to-mixer-groups",
        "optimize-text-mesh-pro",
        "project-auditor-fixes",
        "generate-editor-search-query",
        "systematic-debugging",
        "verification-before-completion",
        "ponytail",
        "ponytail-review",
        "graphify",
    ],
    "gamedev-2d": [
        "unity-cli",
        "unity-pipeline",
        "unity-package-management",
        "new-unity-project",
        "craft-game-floors",
        "create-ui",
        "create-2d-physics",
        "configure-2d-pixel-perfect",
        "create-tile-palette-or-rule-tiles",
        "manage-sprite-atlas",
        "sprite-editor",
        "sprite-segment-3x3grid",
        "optimize-audio",
        "systematic-debugging",
        "ponytail",
        "graphify",
    ],
    "general-dev": [
        "systematic-debugging",
        "verification-before-completion",
        "ponytail",
        "ponytail-review",
        "ponytail-audit",
        "ponytail-debt",
        "graphify",
        "contrarian",
        "document-optimizer",
    ],
    "minimal": [
        "systematic-debugging",
        "ponytail",
        "graphify",
    ],
}


def _mask_secret_value(value: str) -> str:
    return f"{value[:4]}••••••••" if len(value) > 8 else "••••••••"


def _looks_like_secret_key(key: str) -> bool:
    low = key.lower()
    return any(hint in low for hint in SECRET_KEY_HINTS)


def _looks_like_secret_value(value: str) -> bool:
    low = value.lower()
    return any(low.startswith(prefix) for prefix in SECRET_VALUE_PREFIXES)


def _mask_url_secrets(url: str) -> str:
    try:
        parts = urllib.parse.urlsplit(url)
    except ValueError:
        return url
    if not parts.query:
        return url
    masked_pairs: list[tuple[str, str]] = []
    changed = False
    for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True):
        if v and (_looks_like_secret_key(k) or _looks_like_secret_value(v)):
            masked_pairs.append((k, _mask_secret_value(v)))
            changed = True
        else:
            masked_pairs.append((k, v))
    if not changed:
        return url
    return urllib.parse.urlunsplit(
        (parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(masked_pairs), parts.fragment)
    )


def _mask_args_secrets(args: list[Any]) -> list[Any]:
    masked: list[Any] = []
    mask_next = False
    for item in args:
        if not isinstance(item, str):
            masked.append(mask_sensitive_config(item))
            mask_next = False
            continue
        if mask_next:
            masked.append(_mask_secret_value(item))
            mask_next = False
            continue
        if "=" in item and item.startswith("-"):
            flag, val = item.split("=", 1)
            if val and (_looks_like_secret_key(flag) or _looks_like_secret_value(val)):
                masked.append(f"{flag}={_mask_secret_value(val)}")
                continue
        if item.startswith("-") and _looks_like_secret_key(item):
            masked.append(item)
            mask_next = True
            continue
        if _looks_like_secret_value(item):
            masked.append(_mask_secret_value(item))
            continue
        if item.startswith(("http://", "https://")):
            masked.append(_mask_url_secrets(item))
            continue
        masked.append(item)
    return masked


def mask_sensitive_config(obj: Any, parent_key: str = "") -> Any:
    if isinstance(obj, dict):
        masked: dict[str, Any] = {}
        for k, v in obj.items():
            k_str = str(k)
            k_low = k_str.lower()
            if parent_key.lower() in ("env", "headers") and isinstance(v, str) and v:
                if _looks_like_secret_key(k_str) or _looks_like_secret_value(v) or len(v) >= 20:
                    masked[k] = _mask_secret_value(v)
                else:
                    masked[k] = v
            elif k_low in ("url", "serverurl") and isinstance(v, str) and v:
                masked[k] = _mask_url_secrets(v)
            elif k_low == "args" and isinstance(v, list):
                masked[k] = _mask_args_secrets(v)
            elif _looks_like_secret_key(k_str) and isinstance(v, str) and v:
                masked[k] = _mask_secret_value(v)
            else:
                masked[k] = mask_sensitive_config(v, parent_key=k_str)
        return masked
    if isinstance(obj, list):
        return [mask_sensitive_config(item, parent_key=parent_key) for item in obj]
    return obj


def validate_name(name: str, label: str = "Profil") -> str:
    cleaned = (name or "").strip()
    if not cleaned or ".." in cleaned or not NAME_RE.match(cleaned):
        raise ValueError(
            f"{label} adı geçersiz / Invalid name. Use letters, digits, '.', '-' or '_'."
        )
    return cleaned


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return default


def _read_json_checked(path: Path) -> tuple[Any, str]:
    if not path.exists():
        return None, ""
    try:
        return json.loads(path.read_text(encoding="utf-8-sig")), ""
    except (OSError, json.JSONDecodeError) as exc:
        return None, f"{path.name}: {exc}"


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def _timestamp_slug() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")


def _parse_backup_timestamp(path: Path, prefix: str) -> str:
    stem = path.stem
    raw = stem[len(prefix) :] if stem.startswith(prefix) else ""
    for fmt in ("%Y%m%d_%H%M%S_%f", "%Y%m%d_%H%M%S"):
        try:
            return datetime.strptime(raw, fmt).isoformat(timespec="seconds")
        except ValueError:
            continue
    try:
        return datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec="seconds")
    except OSError:
        return ""


def _extract_yaml_field(fm: str, key: str) -> str:
    m = re.search(
        rf"^{re.escape(key)}:\s*(?:[>|]-?\s*\n((?:[ \t]+.+\n?)+)|(.+))$",
        fm,
        re.MULTILINE,
    )
    if not m:
        return ""
    if m.group(1):
        return " ".join(line.strip() for line in m.group(1).splitlines()).strip()
    if m.group(2):
        return m.group(2).strip().strip("\"'")
    return ""


def _parse_skill_frontmatter(skill_dir: Path) -> dict[str, str]:
    skill_md = skill_dir / "SKILL.md"
    sid = skill_dir.name
    if not skill_md.exists():
        return {"name": sid, "raw": "", "tr": "", "en": "", "category": ""}
    try:
        text = skill_md.read_text(encoding="utf-8-sig", errors="replace")[:6000]
    except OSError:
        return {"name": sid, "raw": "", "tr": "", "en": "", "category": ""}

    name = sid
    desc = ""
    desc_tr = ""
    desc_en = ""
    category = ""

    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            fm = parts[1]
            parsed_name = _extract_yaml_field(fm, "name")
            if parsed_name:
                name = parsed_name
            desc = _extract_yaml_field(fm, "description")
            desc_tr = _extract_yaml_field(fm, "description_tr")
            desc_en = _extract_yaml_field(fm, "description_en")
            category = _extract_yaml_field(fm, "category")

    if not desc:
        for line in text.splitlines():
            s = line.strip()
            if s and not s.startswith("#") and not s.startswith("---"):
                desc = s
                break

    return {"name": name, "raw": desc, "tr": desc_tr, "en": desc_en, "category": category}


def resolve_skill_descriptions(sid: str, fm: dict[str, str]) -> dict[str, str]:
    cat = SKILL_TRANSLATIONS.get(sid, {})
    raw = fm.get("raw", "")
    en_val = fm.get("en") or cat.get("en") or raw
    tr_val = fm.get("tr") or cat.get("tr") or raw
    return {"tr": tr_val, "en": en_val}


def resolve_profile_descriptions(name: str, stored_desc: str) -> dict[str, str]:
    cat = PROFILE_TRANSLATIONS.get(name)
    cleaned = (stored_desc or "").strip()
    if not cat:
        return {"tr": cleaned, "en": cleaned}
    if not cleaned or cleaned in (cat["tr"], cat["en"]):
        return {"tr": cat["tr"], "en": cat["en"]}
    legacy_defaults = (
        "3D game development with Unity",
        "Unity C# gameplay",
        "2D Unity game development",
        "General software engineering",
        "End-to-end app cloning",
        "Academic writing",
        "Lightweight core coding",
        "Activate all installed",
    )
    if any(cleaned.startswith(prefix) for prefix in legacy_defaults):
        return {"tr": cat["tr"], "en": cat["en"]}
    return {"tr": cleaned, "en": cleaned}


def resolve_mcp_descriptions(name: str, transport: str, summary: str) -> dict[str, str]:
    key = name.lower()
    if key in MCP_TRANSLATIONS:
        return dict(MCP_TRANSLATIONS[key])
    for known_key, val in MCP_TRANSLATIONS.items():
        if known_key in key:
            return dict(val)
    if transport == "http":
        return {
            "tr": f"Uzak Streamable HTTP MCP sunucusu ({summary or name}).",
            "en": f"Remote Streamable HTTP MCP server ({summary or name}).",
        }
    return {
        "tr": f"Yerel Stdio MCP sunucusu ({summary or name}).",
        "en": f"Local Stdio MCP server ({summary or name}).",
    }


def _normalize_known_category(raw_cat: str) -> str:
    cleaned = raw_cat.strip()
    if not cleaned:
        return ""
    low = cleaned.lower()
    for key, labels in CATEGORY_TRANSLATIONS.items():
        if low in (key.lower(), labels["tr"].lower(), labels["en"].lower()):
            return key
    return cleaned


def _format_prefix_category(prefix: str) -> str:
    if len(prefix) <= 3 and prefix.isalpha():
        return _normalize_known_category(prefix.upper())
    return _normalize_known_category(prefix.capitalize())


def _skill_prefix_candidate(skill_id: str) -> str:
    parts = re.split(r"[-_.]", skill_id.lower())
    if len(parts) < 2:
        return ""
    first = parts[0].strip()
    if len(first) < 2 or first in GENERIC_SKILL_PREFIXES or not first[0].isalpha():
        return ""
    return first


def categorize_skill(skill_id: str, frontmatter_category: str = "") -> str:
    if frontmatter_category and frontmatter_category.strip():
        return _normalize_known_category(frontmatter_category)
    s = skill_id.lower()
    if s.startswith("blender-") or s == "tripo-studio-mcp":
        return "Blender & 3D"
    if s.startswith("aws-") or s.endswith("-aws") or s.startswith("amazon-") or s == "ocr-document-processing-skill":
        return "AWS"
    if s.startswith("replica-"):
        return "Replica"
    if s.startswith("ponytail"):
        return "Ponytail"
    unity_keywords = (
        "unity",
        "urp",
        "shader-graph",
        "sprite",
        "tile-palette",
        "2d-",
        "3d-physics",
        "light-scene",
        "audio",
        "text-mesh-pro",
        "craft-game",
        "create-ui",
        "ai-navigation",
        "project-auditor",
        "editor-search",
        "multiplayer",
        "live-game",
        "vivox",
        "in-app-purchases",
        "levelplay",
        "telemetry",
        "cloud-build",
        "create-xr",
        "cad-models",
        "transform-cli",
        "optimize-web",
        "render-graph",
        "gtk",
    )
    if any(k in s for k in unity_keywords):
        return "Unity"
    if s in {"academic-humanizer", "feynman", "llm-council", "document-optimizer", "contrarian"}:
        return "Akademik & Analiz"
    if s in {"systematic-debugging", "verification-before-completion", "graphify"}:
        return "Çekirdek & Debug"
    return "Diğer"


def categorize_skill_collection(
    frontmatters_by_id: dict[str, dict[str, str]],
) -> dict[str, str]:
    initial: dict[str, str] = {}
    prefix_buckets: dict[str, list[str]] = {}
    for sid, fm in frontmatters_by_id.items():
        cat = categorize_skill(sid, fm.get("category", ""))
        initial[sid] = cat
        if cat == "Diğer":
            cand = _skill_prefix_candidate(sid)
            if cand:
                prefix_buckets.setdefault(cand, []).append(sid)

    for prefix, sids in prefix_buckets.items():
        if len(sids) >= 2:
            auto_cat = _format_prefix_category(prefix)
            for sid in sids:
                initial[sid] = auto_cat

    return initial


def get_curated_packs() -> list[dict[str, Any]]:
    data = _read_json(PACKS_FILE, {"packs": []})
    packs = data.get("packs", []) if isinstance(data, dict) else []
    return packs if isinstance(packs, list) else []


def install_curated_pack(pack_id: str, runner: Any = None) -> dict[str, Any]:
    clean_id = (pack_id or "").strip()
    target = next((p for p in get_curated_packs() if str(p.get("id", "")) == clean_id), None)
    if not target:
        raise FileNotFoundError(f"Paket bulunamadı: {clean_id}")
    steps = target.get("installSteps")
    if not isinstance(steps, list) or not steps:
        raise ValueError(f"Paket kurulum adımları tanımlı değil: {clean_id}")

    logs: list[str] = []
    for raw_step in steps:
        if not isinstance(raw_step, list) or not raw_step:
            raise ValueError("Geçersiz kurulum adımı.")
        argv = [str(part) for part in raw_step]
        if runner is not None:
            res = runner(argv)
            if res.returncode != 0:
                err = (res.stderr or res.stdout or "").strip()
                raise RuntimeError(err or f"Komut başarısız oldu ({res.returncode}): {' '.join(argv)}")
            out = (res.stdout or "").strip()
            if out:
                logs.append(out[-1000:])
            continue

        binary = shutil.which(argv[0])
        if not binary:
            raise RuntimeError(f"Gerekli araç PATH üzerinde bulunamadı: {argv[0]}")
        res = subprocess.run(
            [binary, *argv[1:]],
            shell=False,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        if res.returncode != 0:
            err = (res.stderr or res.stdout or "").strip()
            raise RuntimeError(err[-1000:] or f"Komut başarısız oldu ({res.returncode}): {' '.join(argv)}")
        out = (res.stdout or "").strip()
        if out:
            logs.append(out[-1000:])

    return {"id": clean_id, "stepsRun": len(steps), "output": "\n".join(logs)}


class SwitchStore:
    def __init__(self, home_dir: Path | None = None) -> None:
        base = home_dir or Path(
            os.environ.get("SWITCH_UI_HOME")
            or os.environ.get("SKILL_SWITCH_HOME")
            or os.environ.get("MCP_SWITCH_HOME")
            or Path.home()
        )
        self.base_dir = Path(base)
        self._explicit_home = home_dir is not None

        custom_skills = os.environ.get("SWITCH_UI_SKILLS_DIR") if home_dir is None else None
        custom_mcp = os.environ.get("SWITCH_UI_MCP_CONFIG") if home_dir is None else None

        self.skills_active_dir = (
            Path(custom_skills) if custom_skills else (self.base_dir / ".gemini" / "config" / "skills")
        )
        self.skills_data_dir = self.base_dir / ".gemini" / "antigravity" / "skill-switcher"
        self.skills_vault_dir = self.skills_data_dir / "vault"
        self.skills_profiles_dir = self.skills_data_dir / "profiles"
        self.skills_current_file = self.skills_data_dir / "current_profile.txt"
        self.skills_backups_dir = self.skills_data_dir / "backups"

        self.mcp_config_dir = self.base_dir / ".gemini" / "config"
        self.mcp_profiles_dir = self.mcp_config_dir / "profiles"
        self.mcp_active_config = (
            Path(custom_mcp) if custom_mcp else (self.mcp_config_dir / "mcp_config.json")
        )
        self.mcp_current_file = self.mcp_config_dir / "current_profile.txt"
        self.mcp_library_file = self.mcp_profiles_dir / "library.json"
        self.mcp_targets_file = self.mcp_config_dir / "active_targets.json"
        self.mcp_backups_dir = self.mcp_profiles_dir / "backups"

    def ensure_initialized(self) -> dict[str, bool]:
        bootstrapped = {"skills": False, "mcp": False}

        try:
            self._ensure_skill_dirs()
            existing_skill_profiles = list(self.skills_profiles_dir.glob("*.json"))
            if not existing_skill_profiles:
                active_ids = sorted(self._scan_skill_dirs(self.skills_active_dir).keys(), key=str.lower)
                vault_ids = sorted(self._scan_skill_dirs(self.skills_vault_dir).keys(), key=str.lower)
                installed = set(active_ids) | set(vault_ids)

                self.save_skill_profile("all", ["*"], PROFILE_TRANSLATIONS["all"]["en"])
                if active_ids:
                    self.save_skill_profile("default", active_ids, PROFILE_TRANSLATIONS["default"]["en"])
                    if not self.skills_current_file.exists():
                        self.skills_current_file.write_text("default", encoding="utf-8")
                else:
                    if not self.skills_current_file.exists():
                        self.skills_current_file.write_text("all", encoding="utf-8")

                for preset_name, preset_skills in PRESET_SKILL_LISTS.items():
                    present = [s for s in preset_skills if s in installed]
                    if len(present) >= 2:
                        self.save_skill_profile(
                            preset_name,
                            preset_skills,
                            PROFILE_TRANSLATIONS[preset_name]["en"],
                        )
                bootstrapped["skills"] = True
        except OSError:
            pass

        try:
            self._ensure_mcp_dirs()
            existing_mcp_profiles = [
                p for p in self.mcp_profiles_dir.glob("*.json") if p.stem.lower() != "library"
            ]
            active_cfg, cfg_err = _read_json_checked(self.mcp_active_config)
            if cfg_err:
                return bootstrapped
            active_servers = (
                dict(active_cfg.get("mcpServers", {}))
                if isinstance(active_cfg, dict) and isinstance(active_cfg.get("mcpServers"), dict)
                else {}
            )
            if not self.mcp_library_file.exists():
                _write_json(self.mcp_library_file, {"mcpServers": active_servers})
            if not existing_mcp_profiles:
                _write_json(
                    self.mcp_profiles_dir / "default.json",
                    {"mcpServers": active_servers},
                )
                _write_json(self.mcp_profiles_dir / "minimal.json", {"mcpServers": {}})
                if not self.mcp_current_file.exists():
                    self.mcp_current_file.write_text("default", encoding="utf-8")
                bootstrapped["mcp"] = True
        except OSError:
            pass

        return bootstrapped

    def doctor_report(self) -> dict[str, Any]:
        boot = self.ensure_initialized()
        sk = self.get_skills_state()
        mc = self.get_mcp_state()
        return {
            "ok": not bool(mc.get("configWarning")),
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "bootstrappedOnRun": boot,
            "configWarning": mc.get("configWarning", ""),
            "paths": {
                "skillsActiveDir": str(self.skills_active_dir),
                "skillsVaultDir": str(self.skills_vault_dir),
                "skillsProfilesDir": str(self.skills_profiles_dir),
                "mcpActiveConfig": str(self.mcp_active_config),
                "mcpProfilesDir": str(self.mcp_profiles_dir),
            },
            "counts": {
                "totalSkills": sk["totalCount"],
                "activeSkills": sk["activeCount"],
                "vaultSkills": sk["vaultCount"],
                "skillProfiles": len(sk["profiles"]),
                "totalMcpServers": mc["totalServers"],
                "activeMcpServers": mc["activeCount"],
                "mcpProfiles": len(mc["profiles"]),
            },
        }

    def _ensure_skill_dirs(self) -> None:
        self.skills_active_dir.mkdir(parents=True, exist_ok=True)
        self.skills_vault_dir.mkdir(parents=True, exist_ok=True)
        self.skills_profiles_dir.mkdir(parents=True, exist_ok=True)
        self.skills_backups_dir.mkdir(parents=True, exist_ok=True)

    def _scan_skill_dirs(self, root: Path) -> dict[str, Path]:
        result: dict[str, Path] = {}
        if not root.exists():
            return result
        for child in sorted(root.iterdir(), key=lambda p: p.name.lower()):
            if child.is_dir() and not child.name.startswith("."):
                result[child.name] = child
        return result

    def get_skills_state(self) -> dict[str, Any]:
        active_map = self._scan_skill_dirs(self.skills_active_dir)
        vault_map = self._scan_skill_dirs(self.skills_vault_dir)
        all_ids = sorted(set(active_map) | set(vault_map), key=str.lower)

        paths_by_id: dict[str, tuple[Path, str]] = {}
        fms_by_id: dict[str, dict[str, str]] = {}
        for sid in all_ids:
            in_active = sid in active_map
            in_vault = sid in vault_map
            if in_active and in_vault:
                status = "conflict"
                path = active_map[sid]
            elif in_active:
                status = "active"
                path = active_map[sid]
            else:
                status = "vault"
                path = vault_map[sid]
            paths_by_id[sid] = (path, status)
            fms_by_id[sid] = _parse_skill_frontmatter(path)

        resolved_cats = categorize_skill_collection(fms_by_id)
        categories_map: dict[str, dict[str, str]] = dict(CATEGORY_TRANSLATIONS)

        skills = []
        for sid in all_ids:
            _, status = paths_by_id[sid]
            fm = fms_by_id[sid]
            descs = resolve_skill_descriptions(sid, fm)
            cat_key = resolved_cats[sid]
            cat_i18n = categories_map.setdefault(cat_key, {"tr": cat_key, "en": cat_key})
            skills.append(
                {
                    "id": sid,
                    "name": fm["name"],
                    "description": descs["tr"] or descs["en"],
                    "descriptions": descs,
                    "category": cat_key,
                    "categoryLabels": cat_i18n,
                    "status": status,
                }
            )

        current_profile = ""
        if self.skills_current_file.exists():
            current_profile = self.skills_current_file.read_text(encoding="utf-8-sig").strip()

        profiles = []
        if self.skills_profiles_dir.exists():
            for pfile in sorted(self.skills_profiles_dir.glob("*.json"), key=lambda p: p.stem.lower()):
                data = _read_json(pfile, None)
                if not isinstance(data, dict):
                    continue
                raw_skills = data.get("skills", [])
                if not isinstance(raw_skills, list):
                    raw_skills = []
                is_wildcard = "*" in raw_skills
                raw_desc = str(data.get("description", ""))
                p_descs = resolve_profile_descriptions(pfile.stem, raw_desc)
                profiles.append(
                    {
                        "name": pfile.stem,
                        "description": raw_desc,
                        "descriptions": p_descs,
                        "skills": raw_skills,
                        "isWildcard": is_wildcard,
                        "count": len(all_ids) if is_wildcard else len(raw_skills),
                        "isActive": pfile.stem == current_profile,
                    }
                )

        return {
            "currentProfile": current_profile,
            "activeCount": len(active_map),
            "vaultCount": len(vault_map),
            "totalCount": len(all_ids),
            "categories": categories_map,
            "skills": skills,
            "profiles": profiles,
            "backups": self.list_skill_backups(),
        }

    def _locate_skill_dir(self, skill_id: str) -> tuple[Path, str]:
        clean_id = validate_name(skill_id, "Skill")
        active_path = self.skills_active_dir / clean_id
        vault_path = self.skills_vault_dir / clean_id
        if active_path.is_dir() and vault_path.is_dir():
            return active_path, "conflict"
        if active_path.is_dir():
            return active_path, "active"
        if vault_path.is_dir():
            return vault_path, "vault"
        raise FileNotFoundError(f"Skill bulunamadı: {clean_id}")

    def get_skill_detail(self, skill_id: str) -> dict[str, Any]:
        path, status = self._locate_skill_dir(skill_id)
        active_map = self._scan_skill_dirs(self.skills_active_dir)
        vault_map = self._scan_skill_dirs(self.skills_vault_dir)
        merged_dirs = {**vault_map, **active_map}
        fms_by_id = {sid: _parse_skill_frontmatter(p) for sid, p in merged_dirs.items()}
        fm = fms_by_id.get(path.name) or _parse_skill_frontmatter(path)
        descs = resolve_skill_descriptions(path.name, fm)
        cat_key = categorize_skill_collection(fms_by_id).get(
            path.name, categorize_skill(path.name, fm.get("category", ""))
        )
        skill_md = path / "SKILL.md"
        content = ""
        if skill_md.exists():
            try:
                content = skill_md.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                content = ""
        return {
            "id": path.name,
            "name": fm["name"],
            "description": descs["tr"] or descs["en"],
            "descriptions": descs,
            "category": cat_key,
            "categoryLabels": CATEGORY_TRANSLATIONS.get(cat_key, {"tr": cat_key, "en": cat_key}),
            "status": status,
            "path": str(path),
            "content": content,
        }

    def update_skill_md(self, skill_id: str, content: str) -> dict[str, Any]:
        path, _ = self._locate_skill_dir(skill_id)
        if not isinstance(content, str) or not content.strip():
            raise ValueError("SKILL.md içeriği boş olamaz.")
        skill_md = path / "SKILL.md"
        tmp = path / "SKILL.md.tmp"
        tmp.write_text(content, encoding="utf-8")
        tmp.replace(skill_md)
        return self.get_skill_detail(path.name)

    def delete_skill(self, skill_id: str) -> dict[str, Any]:
        self._ensure_skill_dirs()
        clean_id = validate_name(skill_id, "Skill")
        active_path = self.skills_active_dir / clean_id
        vault_path = self.skills_vault_dir / clean_id
        if not active_path.is_dir() and not vault_path.is_dir():
            raise FileNotFoundError(f"Skill bulunamadı: {clean_id}")

        trash_root = self.skills_backups_dir / "deleted_skills"
        trash_root.mkdir(parents=True, exist_ok=True)
        stamp = _timestamp_slug()
        archived_to: list[str] = []

        if active_path.is_dir():
            dest = trash_root / f"{clean_id}_active_{stamp}"
            shutil.move(str(active_path), str(dest))
            archived_to.append(str(dest))
        if vault_path.is_dir():
            dest = trash_root / f"{clean_id}_vault_{stamp}"
            shutil.move(str(vault_path), str(dest))
            archived_to.append(str(dest))

        return {"id": clean_id, "archivedTo": archived_to}

    def save_skill_profile(
        self, name: str, skills: list[str], description: str = ""
    ) -> dict[str, Any]:
        self._ensure_skill_dirs()
        clean_name = validate_name(name, "Skill profili")
        if "*" in skills:
            clean_skills = ["*"]
        else:
            seen: set[str] = set()
            clean_skills = []
            for s in skills:
                s_clean = str(s).strip()
                if s_clean and s_clean not in seen:
                    seen.add(s_clean)
                    clean_skills.append(s_clean)
        payload = {
            "description": str(description or "").strip(),
            "skills": clean_skills,
        }
        _write_json(self.skills_profiles_dir / f"{clean_name}.json", payload)
        return {"name": clean_name, **payload}

    def delete_skill_profile(self, name: str) -> None:
        clean_name = validate_name(name, "Skill profili")
        if clean_name == "all":
            raise ValueError("'all' profili silinemez / 'all' profile cannot be deleted.")
        pfile = self.skills_profiles_dir / f"{clean_name}.json"
        if not pfile.exists():
            raise FileNotFoundError(f"Profil bulunamadı: {clean_name}")
        pfile.unlink()
        if self.skills_current_file.exists():
            if self.skills_current_file.read_text(encoding="utf-8-sig").strip() == clean_name:
                self.skills_current_file.write_text("", encoding="utf-8")

    def merge_skill_profiles(
        self, new_name: str, source_names: list[str], description: str = ""
    ) -> dict[str, Any]:
        if len(source_names) < 2:
            raise ValueError("Birleştirmek için en az 2 profil seçmelisiniz.")
        merged: list[str] = []
        seen: set[str] = set()
        for src in source_names:
            src_clean = validate_name(src, "Kaynak profil")
            pfile = self.skills_profiles_dir / f"{src_clean}.json"
            if not pfile.exists():
                raise FileNotFoundError(f"Kaynak profil bulunamadı: {src_clean}")
            data = _read_json(pfile, {})
            if not isinstance(data, dict):
                continue
            for s in data.get("skills", []):
                if s == "*":
                    merged = ["*"]
                    break
                if s not in seen:
                    seen.add(s)
                    merged.append(s)
            if merged == ["*"]:
                break
        desc = description.strip() or f"Merged: {' + '.join(source_names)}"
        return self.save_skill_profile(new_name, merged, desc)

    def _backup_skills_state(self, reason: str) -> None:
        self._ensure_skill_dirs()
        active_ids = sorted(self._scan_skill_dirs(self.skills_active_dir).keys())
        current = (
            self.skills_current_file.read_text(encoding="utf-8-sig").strip()
            if self.skills_current_file.exists()
            else ""
        )
        backup_file = self.skills_backups_dir / f"snapshot_{_timestamp_slug()}.json"
        _write_json(
            backup_file,
            {
                "timestamp": datetime.now().isoformat(),
                "reason": reason,
                "previous_profile": current,
                "active_skills": active_ids,
            },
        )
        backups = sorted(self.skills_backups_dir.glob("snapshot_*.json"))
        for old in backups[:-MAX_BACKUPS]:
            old.unlink(missing_ok=True)

    def _apply_skill_set(self, raw_skills: list[str], profile_id: str) -> dict[str, Any]:
        self._ensure_skill_dirs()
        active_map = self._scan_skill_dirs(self.skills_active_dir)
        vault_map = self._scan_skill_dirs(self.skills_vault_dir)
        all_ids = set(active_map) | set(vault_map)
        conflicts = set(active_map) & set(vault_map)

        target_set = (
            (all_ids - conflicts)
            if "*" in raw_skills
            else {str(s).strip() for s in raw_skills if str(s).strip()}
        )

        self._backup_skills_state(f"activate:{profile_id}")

        activated: list[str] = []
        vaulted: list[str] = []
        missing: list[str] = []

        for sid in sorted(active_map):
            if sid in conflicts:
                continue
            if sid not in target_set:
                shutil.move(str(active_map[sid]), str(self.skills_vault_dir / sid))
                vaulted.append(sid)

        for sid in sorted(target_set):
            if sid in conflicts or sid in active_map:
                continue
            if sid in vault_map:
                shutil.move(str(vault_map[sid]), str(self.skills_active_dir / sid))
                activated.append(sid)
            else:
                missing.append(sid)

        self.skills_current_file.write_text(profile_id, encoding="utf-8")
        return {
            "profile": profile_id,
            "activated": activated,
            "vaulted": vaulted,
            "missing": missing,
            "conflicts": sorted(conflicts),
        }

    def activate_skill_profile(self, name: str) -> dict[str, Any]:
        clean_name = validate_name(name, "Skill profili")
        pfile = self.skills_profiles_dir / f"{clean_name}.json"
        if not pfile.exists():
            raise FileNotFoundError(f"Profil bulunamadı: {clean_name}")
        data = _read_json(pfile, None)
        if not isinstance(data, dict) or not isinstance(data.get("skills"), list):
            raise ValueError("Profil dosyası geçersiz.")
        return self._apply_skill_set(data["skills"], clean_name)

    def apply_instant_skills(self, skills: list[str]) -> dict[str, Any]:
        return self._apply_skill_set(skills, INSTANT_PROFILE_ID)

    def export_skills_to_project(
        self, project_dir: str, skills: list[str], profile_name: str = ""
    ) -> dict[str, Any]:
        raw_dir = (project_dir or "").strip()
        if not raw_dir:
            raise ValueError("Proje klasörü yolu boş olamaz / Project directory is required.")
        target_root = Path(raw_dir).expanduser().resolve()
        if not target_root.exists() or not target_root.is_dir():
            raise FileNotFoundError(f"Proje klasörü bulunamadı: {target_root}")

        if "*" in skills:
            active_ids = set(self._scan_skill_dirs(self.skills_active_dir).keys())
            vault_ids = set(self._scan_skill_dirs(self.skills_vault_dir).keys())
            resolved = sorted(active_ids | vault_ids, key=str.lower)
            clean_skills = resolved if resolved else ["*"]
        else:
            seen: set[str] = set()
            clean_skills = []
            for s in skills:
                s_clean = str(s).strip()
                if s_clean and s_clean not in seen:
                    seen.add(s_clean)
                    clean_skills.append(s_clean)
            clean_skills.sort(key=str.lower)

        out_path = target_root / ".agents" / "skills.json"
        existing = _read_json(out_path, {})
        payload = dict(existing) if isinstance(existing, dict) else {}
        payload["include_only"] = clean_skills
        clean_prof = (profile_name or "").strip()
        if clean_prof and clean_prof != INSTANT_PROFILE_ID:
            payload["profile"] = clean_prof
        elif "profile" in payload and clean_prof == INSTANT_PROFILE_ID:
            del payload["profile"]

        _write_json(out_path, payload)
        return {
            "path": str(out_path),
            "count": len(clean_skills),
            "include_only": clean_skills,
        }

    def list_skill_backups(self) -> list[dict[str, Any]]:
        if not self.skills_backups_dir.exists():
            return []
        items: list[dict[str, Any]] = []
        for path in sorted(self.skills_backups_dir.glob("snapshot_*.json"), reverse=True):
            data = _read_json(path, None)
            if not isinstance(data, dict):
                continue
            active_skills = data.get("active_skills", [])
            if not isinstance(active_skills, list):
                active_skills = []
            ts = str(data.get("timestamp", "")).strip() or _parse_backup_timestamp(path, "snapshot_")
            items.append(
                {
                    "id": path.name,
                    "timestamp": ts[:19].replace("T", " "),
                    "reason": str(data.get("reason", "")),
                    "previousProfile": str(data.get("previous_profile", "")),
                    "activeSkills": [str(s) for s in active_skills],
                    "count": len(active_skills),
                }
            )
        return items[:MAX_BACKUPS]

    def restore_skill_backup(self, backup_id: str) -> dict[str, Any]:
        clean_id = (backup_id or "").strip()
        if not SKILL_BACKUP_RE.match(clean_id):
            raise ValueError("Geçersiz yedek kimliği / Invalid backup id.")
        path = self.skills_backups_dir / clean_id
        if not path.exists():
            raise FileNotFoundError(f"Yedek bulunamadı: {clean_id}")
        data = _read_json(path, None)
        if not isinstance(data, dict) or not isinstance(data.get("active_skills"), list):
            raise ValueError("Yedek dosyası geçersiz.")
        prev = str(data.get("previous_profile", "")).strip()
        profile_id = prev if prev and (prev == INSTANT_PROFILE_ID or (self.skills_profiles_dir / f"{prev}.json").exists()) else INSTANT_PROFILE_ID
        return self._apply_skill_set([str(s) for s in data["active_skills"]], profile_id)

    def _ensure_mcp_dirs(self) -> None:
        self.mcp_config_dir.mkdir(parents=True, exist_ok=True)
        self.mcp_profiles_dir.mkdir(parents=True, exist_ok=True)
        self.mcp_backups_dir.mkdir(parents=True, exist_ok=True)

    def _load_mcp_library(self) -> dict[str, Any]:
        lib = _read_json(self.mcp_library_file, {"mcpServers": {}})
        servers = dict(lib.get("mcpServers", {})) if isinstance(lib, dict) and isinstance(lib.get("mcpServers"), dict) else {}
        active_cfg = _read_json(self.mcp_active_config, {"mcpServers": {}})
        if isinstance(active_cfg, dict) and isinstance(active_cfg.get("mcpServers"), dict):
            for k, v in active_cfg["mcpServers"].items():
                servers.setdefault(k, v)
        return servers

    def _backup_mcp_config(self) -> None:
        if not self.mcp_active_config.exists():
            return
        self._ensure_mcp_dirs()
        shutil.copy2(
            self.mcp_active_config,
            self.mcp_backups_dir / f"mcp_config_{_timestamp_slug()}.json",
        )
        backups = sorted(self.mcp_backups_dir.glob("mcp_config_*.json"))
        for old in backups[:-MAX_BACKUPS]:
            old.unlink(missing_ok=True)

    def _write_active_mcp_servers(self, servers: dict[str, Any]) -> None:
        existing = _read_json(self.mcp_active_config, {})
        payload = dict(existing) if isinstance(existing, dict) else {}
        payload["mcpServers"] = servers
        _write_json(self.mcp_active_config, payload)

    def _mcp_client_registry(self) -> dict[str, Path]:
        if sys.platform == "win32":
            if self._explicit_home:
                appdata = self.base_dir / "AppData" / "Roaming"
            else:
                appdata_env = os.environ.get("MCP_SWITCH_APPDATA") or os.environ.get("APPDATA")
                appdata = Path(appdata_env) if appdata_env else (self.base_dir / "AppData" / "Roaming")
            claude_path = appdata / "Claude" / "claude_desktop_config.json"
        elif sys.platform == "darwin":
            claude_path = self.base_dir / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
        else:
            claude_path = self.base_dir / ".config" / "Claude" / "claude_desktop_config.json"
        return {
            "gemini": self.mcp_active_config,
            "cursor": self.base_dir / ".cursor" / "mcp.json",
            "claude": claude_path,
            "opencode": self.base_dir / ".opencode" / "mcp.json",
            "codex": self.base_dir / ".codex" / "mcp.json",
            "windsurf": self.base_dir / ".codeium" / "windsurf" / "mcp_config.json",
        }

    def _enabled_mcp_target_ids(self) -> list[str]:
        raw = _read_json(self.mcp_targets_file, ["gemini"])
        if not isinstance(raw, list):
            return ["gemini"]
        result = ["gemini"]
        for item in raw:
            cid = str(item).strip().lower()
            if cid in MCP_CLIENT_LABELS and cid not in result:
                result.append(cid)
        return result

    def get_mcp_sync_targets(self) -> list[dict[str, Any]]:
        registry = self._mcp_client_registry()
        enabled = set(self._enabled_mcp_target_ids())
        items: list[dict[str, Any]] = []
        for cid, label in MCP_CLIENT_LABELS.items():
            path = registry[cid]
            items.append(
                {
                    "id": cid,
                    "label": label,
                    "path": str(path),
                    "detected": path.exists() or path.parent.exists(),
                    "enabled": cid == "gemini" or cid in enabled,
                    "primary": cid == "gemini",
                }
            )
        return items

    def _harvest_unknown_servers_from_data(
        self, data: Any, library: dict[str, Any]
    ) -> list[str]:
        if not isinstance(data, dict) or not isinstance(data.get("mcpServers"), dict):
            return []
        harvested: list[str] = []
        for raw_name, scfg in data["mcpServers"].items():
            sname = str(raw_name).strip()
            if not sname or ".." in sname or not NAME_RE.match(sname) or sname in library:
                continue
            if not isinstance(scfg, dict):
                continue
            has_cmd = bool(str(scfg.get("command", "")).strip())
            has_url = bool(str(scfg.get("url") or scfg.get("serverUrl") or "").strip())
            if has_cmd or has_url:
                library[sname] = scfg
                harvested.append(sname)
        return harvested

    def save_mcp_sync_targets(self, targets: list[str]) -> list[str]:
        self._ensure_mcp_dirs()
        cleaned = ["gemini"]
        for item in targets:
            cid = str(item).strip().lower()
            if not cid:
                continue
            if cid not in MCP_CLIENT_LABELS:
                raise ValueError(f"Geçersiz hedef istemci / Invalid target client: {cid}")
            if cid not in cleaned:
                cleaned.append(cid)
        _write_json(self.mcp_targets_file, cleaned)

        registry = self._mcp_client_registry()
        library = self._load_mcp_library()
        changed = False
        for cid in cleaned:
            if cid == "gemini":
                continue
            existing, err = _read_json_checked(registry[cid])
            if not err and self._harvest_unknown_servers_from_data(existing, library):
                changed = True
        if changed:
            _write_json(self.mcp_library_file, {"mcpServers": library})
        return cleaned

    def _backup_client_config(self, cid: str, path: Path) -> None:
        if not path.exists():
            return
        try:
            shutil.copy2(path, self.mcp_backups_dir / f"client_{cid}_{_timestamp_slug()}.json")
            client_baks = sorted(self.mcp_backups_dir.glob(f"client_{cid}_*.json"))
            for old in client_baks[:-MAX_BACKUPS]:
                old.unlink(missing_ok=True)
        except OSError:
            pass

    def _sync_mcp_to_other_targets(self, servers: dict[str, Any]) -> list[dict[str, Any]]:
        registry = self._mcp_client_registry()
        library = self._load_mcp_library()
        library_changed = False
        results: list[dict[str, Any]] = []
        for cid in self._enabled_mcp_target_ids():
            if cid == "gemini":
                continue
            path = registry[cid]
            existing, err = _read_json_checked(path)
            if err:
                results.append({"id": cid, "ok": False, "error": err})
                continue
            if existing is not None and not isinstance(existing, dict):
                results.append({"id": cid, "ok": False, "error": f"{path.name}: expected JSON object"})
                continue
            harvested = self._harvest_unknown_servers_from_data(existing, library)
            if harvested:
                library_changed = True
            self._backup_client_config(cid, path)
            payload = dict(existing) if isinstance(existing, dict) else {}
            payload["mcpServers"] = servers
            try:
                _write_json(path, payload)
                results.append({"id": cid, "ok": True, "harvested": harvested})
            except OSError as exc:
                results.append({"id": cid, "ok": False, "error": str(exc)})
        if library_changed:
            _write_json(self.mcp_library_file, {"mcpServers": library})
        return results

    def _apply_mcp_servers(self, servers: dict[str, Any], profile_id: str) -> dict[str, Any]:
        self._ensure_mcp_dirs()
        self._backup_mcp_config()
        self._write_active_mcp_servers(servers)
        self.mcp_current_file.write_text(profile_id, encoding="utf-8")
        synced = self._sync_mcp_to_other_targets(servers)
        return {
            "profile": profile_id,
            "servers": sorted(servers.keys(), key=str.lower),
            "syncedTargets": synced,
        }

    def get_mcp_state(self) -> dict[str, Any]:
        library = self._load_mcp_library()
        active_cfg, config_warning = _read_json_checked(self.mcp_active_config)
        active_servers = (
            dict(active_cfg.get("mcpServers", {}))
            if isinstance(active_cfg, dict) and isinstance(active_cfg.get("mcpServers"), dict)
            else {}
        )
        current_profile = ""
        if self.mcp_current_file.exists():
            current_profile = self.mcp_current_file.read_text(encoding="utf-8-sig").strip()

        servers_list = []
        for sname in sorted(library.keys(), key=str.lower):
            cfg = library[sname] if isinstance(library[sname], dict) else {}
            masked = mask_sensitive_config(cfg)
            url = masked.get("url") or masked.get("serverUrl") or ""
            is_remote = bool(url)
            transport = "http" if is_remote else "stdio"
            summary = (
                url
                if is_remote
                else " ".join(
                    [str(masked.get("command", ""))]
                    + [str(a) for a in masked.get("args", [])[:3]]
                ).strip()
            )
            descs = resolve_mcp_descriptions(sname, transport, summary)
            servers_list.append(
                {
                    "name": sname,
                    "transport": transport,
                    "summary": summary,
                    "descriptions": descs,
                    "maskedConfig": masked,
                    "isActiveNow": sname in active_servers,
                }
            )

        profiles = []
        if self.mcp_profiles_dir.exists():
            for pfile in sorted(self.mcp_profiles_dir.glob("*.json"), key=lambda p: p.stem.lower()):
                if pfile.stem.lower() == "library":
                    continue
                data = _read_json(pfile, None)
                if not isinstance(data, dict):
                    continue
                p_servers = (
                    list(data.get("mcpServers", {}).keys())
                    if isinstance(data.get("mcpServers"), dict)
                    else []
                )
                p_descs = resolve_profile_descriptions(pfile.stem, "")
                profiles.append(
                    {
                        "name": pfile.stem,
                        "descriptions": p_descs,
                        "servers": sorted(p_servers, key=str.lower),
                        "count": len(p_servers),
                        "isActive": pfile.stem == current_profile,
                    }
                )

        return {
            "currentProfile": current_profile,
            "activeCount": len(active_servers),
            "activeServers": sorted(active_servers.keys(), key=str.lower),
            "totalServers": len(servers_list),
            "configWarning": config_warning,
            "servers": servers_list,
            "profiles": profiles,
            "backups": self.list_mcp_backups(),
            "targets": self.get_mcp_sync_targets(),
        }

    def get_mcp_server_detail(self, name: str) -> dict[str, Any]:
        clean_name = validate_name(name, "MCP sunucusu")
        library = self._load_mcp_library()
        if clean_name not in library:
            raise FileNotFoundError(f"Sunucu bulunamadı: {clean_name}")
        return {"name": clean_name, "config": library[clean_name]}

    def save_mcp_profile(self, name: str, server_names: list[str]) -> dict[str, Any]:
        self._ensure_mcp_dirs()
        clean_name = validate_name(name, "MCP profili")
        if clean_name.lower() == "library":
            raise ValueError("'library' profil adı olarak kullanılamaz.")
        library = self._load_mcp_library()
        selected: dict[str, Any] = {}
        for sname in server_names:
            if sname in library:
                selected[sname] = library[sname]
        _write_json(self.mcp_profiles_dir / f"{clean_name}.json", {"mcpServers": selected})
        return {"name": clean_name, "servers": sorted(selected.keys(), key=str.lower)}

    def delete_mcp_profile(self, name: str) -> None:
        clean_name = validate_name(name, "MCP profili")
        if clean_name.lower() == "library":
            raise ValueError("'library' dosyası silinemez.")
        pfile = self.mcp_profiles_dir / f"{clean_name}.json"
        if not pfile.exists():
            raise FileNotFoundError(f"MCP profili bulunamadı: {clean_name}")
        pfile.unlink()
        if self.mcp_current_file.exists():
            if self.mcp_current_file.read_text(encoding="utf-8-sig").strip() == clean_name:
                self.mcp_current_file.write_text("", encoding="utf-8")

    def activate_mcp_profile(self, name: str) -> dict[str, Any]:
        clean_name = validate_name(name, "MCP profili")
        pfile = self.mcp_profiles_dir / f"{clean_name}.json"
        if not pfile.exists():
            raise FileNotFoundError(f"MCP profili bulunamadı: {clean_name}")
        data = _read_json(pfile, None)
        if not isinstance(data, dict) or not isinstance(data.get("mcpServers"), dict):
            raise ValueError("MCP profil dosyası geçersiz.")
        library = self._load_mcp_library()
        resolved = {
            sname: library.get(sname, scfg)
            for sname, scfg in data["mcpServers"].items()
        }
        return self._apply_mcp_servers(resolved, clean_name)

    def apply_instant_mcp(self, server_names: list[str]) -> dict[str, Any]:
        library = self._load_mcp_library()
        selected = {sname: library[sname] for sname in server_names if sname in library}
        return self._apply_mcp_servers(selected, INSTANT_PROFILE_ID)

    def list_mcp_backups(self) -> list[dict[str, Any]]:
        if not self.mcp_backups_dir.exists():
            return []
        items: list[dict[str, Any]] = []
        for path in sorted(self.mcp_backups_dir.glob("mcp_config_*.json"), reverse=True):
            data = _read_json(path, None)
            if not isinstance(data, dict) or not isinstance(data.get("mcpServers"), dict):
                continue
            servers = sorted(str(k) for k in data["mcpServers"].keys())
            ts = _parse_backup_timestamp(path, "mcp_config_")
            items.append(
                {
                    "id": path.name,
                    "timestamp": ts[:19].replace("T", " "),
                    "servers": servers,
                    "count": len(servers),
                }
            )
        return items[:MAX_BACKUPS]

    def restore_mcp_backup(self, backup_id: str) -> dict[str, Any]:
        clean_id = (backup_id or "").strip()
        if not MCP_BACKUP_RE.match(clean_id):
            raise ValueError("Geçersiz MCP yedek kimliği / Invalid MCP backup id.")
        path = self.mcp_backups_dir / clean_id
        if not path.exists():
            raise FileNotFoundError(f"MCP yedeği bulunamadı: {clean_id}")
        data = _read_json(path, None)
        if not isinstance(data, dict) or not isinstance(data.get("mcpServers"), dict):
            raise ValueError("MCP yedek dosyası geçersiz.")
        return self._apply_mcp_servers(data["mcpServers"], INSTANT_PROFILE_ID)

    def save_mcp_server(self, name: str, config: dict[str, Any]) -> dict[str, Any]:
        self._ensure_mcp_dirs()
        clean_name = validate_name(name, "MCP sunucusu")
        if not isinstance(config, dict):
            raise ValueError("Sunucu yapılandırması JSON nesnesi olmalıdır.")
        has_cmd = bool(str(config.get("command", "")).strip())
        has_url = bool(str(config.get("url") or config.get("serverUrl") or "").strip())
        if not (has_cmd or has_url):
            raise ValueError("Sunucu için 'command' veya 'url' alanı zorunludur.")
        library = self._load_mcp_library()
        library[clean_name] = config
        _write_json(self.mcp_library_file, {"mcpServers": library})
        return {"name": clean_name, "config": config}

    def delete_mcp_server(self, name: str) -> None:
        self._ensure_mcp_dirs()
        clean_name = validate_name(name, "MCP sunucusu")
        library = self._load_mcp_library()
        if clean_name not in library:
            raise FileNotFoundError(f"Sunucu bulunamadı: {clean_name}")
        del library[clean_name]
        _write_json(self.mcp_library_file, {"mcpServers": library})
        active_cfg = _read_json(self.mcp_active_config, None)
        if isinstance(active_cfg, dict) and isinstance(active_cfg.get("mcpServers"), dict):
            if clean_name in active_cfg["mcpServers"]:
                self._backup_mcp_config()
                active_servers = dict(active_cfg["mcpServers"])
                del active_servers[clean_name]
                self._write_active_mcp_servers(active_servers)
        registry = self._mcp_client_registry()
        for cid in self._enabled_mcp_target_ids():
            if cid == "gemini":
                continue
            cpath = registry[cid]
            cdata, cerr = _read_json_checked(cpath)
            if not cerr and isinstance(cdata, dict) and isinstance(cdata.get("mcpServers"), dict):
                if clean_name in cdata["mcpServers"]:
                    self._backup_client_config(cid, cpath)
                    updated_servers = dict(cdata["mcpServers"])
                    del updated_servers[clean_name]
                    payload = dict(cdata)
                    payload["mcpServers"] = updated_servers
                    try:
                        _write_json(cpath, payload)
                    except OSError:
                        pass
