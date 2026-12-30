from __future__ import annotations

import zipfile
from pathlib import Path

from switch_ui import VERSION

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"

INCLUDE_FILES = [
    "AGENTS.md",
    "LICENSE",
    "README.md",
    "README.tr.md",
    "plugin.json",
    "pyproject.toml",
    "launch-switch-ui.sh",
    "test_switch_ui.py",
    "assets/logo.svg",
    "skills/agent-loadouts/SKILL.md",
    "switch_ui/__main__.py",
    "switch_ui/i18n.py",
    "switch_ui/packs.json",
    "switch_ui/server.py",
    "switch_ui/store.py",
    "switch_ui/static/index.html",
]


def _init_py_for_edition(edition: str) -> str:
    return (
        "import os\n\n"
        f'VERSION = "{VERSION}"\n'
        f'DEFAULT_EDITION = os.environ.get("SWITCH_UI_EDITION", "{edition}").strip().lower()\n'
        'if DEFAULT_EDITION not in ("tr", "en"):\n'
        f'    DEFAULT_EDITION = "{edition}"\n'
    )


def _bat_for_edition(edition: str) -> str:
    if edition == "en":
        return (
            "@echo off\r\n"
            "title Agent Loadouts - AI Skills & MCP Profile Manager\r\n"
            "agent-loadouts --edition en\r\n"
            "if errorlevel 1 (\r\n"
            "    python -m switch_ui --edition en\r\n"
            ")\r\n"
        )
    return (
        "@echo off\r\n"
        "title Agent Loadouts - AI Skills & MCP Paneli\r\n"
        "agent-loadouts --edition tr\r\n"
        "if errorlevel 1 (\r\n"
        "    python -m switch_ui --edition tr\r\n"
        ")\r\n"
    )


def build_zip(edition: str) -> Path:
    DIST.mkdir(parents=True, exist_ok=True)
    archive_name = f"agent-loadouts-{edition}-v{VERSION}"
    zip_path = DIST / f"{archive_name}.zip"

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in INCLUDE_FILES:
            src = ROOT / rel
            zf.write(src, f"{archive_name}/{rel}")
        zf.writestr(f"{archive_name}/switch_ui/__init__.py", _init_py_for_edition(edition))
        zf.writestr(f"{archive_name}/Launch-SwitchUI.bat", _bat_for_edition(edition))

    return zip_path


def main() -> int:
    tr_zip = build_zip("tr")
    en_zip = build_zip("en")
    print(f"Built TR edition -> {tr_zip}")
    print(f"Built EN edition -> {en_zip}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
