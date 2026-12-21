from __future__ import annotations

import argparse
import json
import sys
import threading
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from . import DEFAULT_EDITION, VERSION
from .store import SwitchStore, get_curated_packs, install_curated_pack

STATIC_DIR = Path(__file__).resolve().parent / "static"
ALLOWED_LOCAL_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


def _is_allowed_host(host_header: str) -> bool:
    raw = (host_header or "").strip()
    if not raw:
        return False
    try:
        parsed = urllib.parse.urlsplit(f"http://{raw}")
    except ValueError:
        return False
    return (parsed.hostname or "").lower() in ALLOWED_LOCAL_HOSTS


def _is_allowed_origin(header_value: str) -> bool:
    raw = (header_value or "").strip()
    if not raw:
        return False
    try:
        parsed = urllib.parse.urlsplit(raw)
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and (parsed.hostname or "").lower() in ALLOWED_LOCAL_HOSTS


def make_handler(store: SwitchStore, edition: str = DEFAULT_EDITION) -> type[BaseHTTPRequestHandler]:
    class SwitchUIHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            pass

        def _send_json(self, status: int, payload: Any) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _send_html(self, path: Path) -> None:
            if not path.exists():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "UI file not found."})
                return
            body = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _drain_request_body(self) -> None:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return
            if 0 < length <= 65536:
                try:
                    self.rfile.read(length)
                except OSError:
                    pass

        def _verify_local_request(self, require_json_content_type: bool = False) -> bool:
            if not _is_allowed_host(self.headers.get("Host", "")):
                self._drain_request_body()
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Forbidden host."})
                return False
            origin = self.headers.get("Origin")
            if origin is not None and not _is_allowed_origin(origin):
                self._drain_request_body()
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Forbidden origin."})
                return False
            if origin is None:
                referer = self.headers.get("Referer")
                if referer is not None and not _is_allowed_origin(referer):
                    self._drain_request_body()
                    self._send_json(HTTPStatus.FORBIDDEN, {"error": "Forbidden referer."})
                    return False
            if require_json_content_type:
                ctype = (self.headers.get("Content-Type") or "").lower()
                if "application/json" not in ctype:
                    self._drain_request_body()
                    self._send_json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Expected application/json."})
                    return False
            return True

        def _read_json_body(self) -> dict[str, Any]:
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError as exc:
                raise ValueError("Invalid Content-Length.") from exc
            if length <= 0:
                return {}
            if length > 2 * 1024 * 1024:
                raise ValueError("Request payload too large.")
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError("Invalid JSON body.") from exc
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object.")
            return data

        def _full_state(self) -> dict[str, Any]:
            return {
                "version": VERSION,
                "edition": edition,
                "skills": store.get_skills_state(),
                "mcp": store.get_mcp_state(),
                "packs": get_curated_packs(),
            }

        def do_GET(self) -> None:
            if not self._verify_local_request(require_json_content_type=False):
                return
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            try:
                if path in ("/", "/index.html"):
                    self._send_html(STATIC_DIR / "index.html")
                elif path == "/api/state":
                    self._send_json(HTTPStatus.OK, self._full_state())
                elif path == "/api/packs":
                    self._send_json(HTTPStatus.OK, {"packs": get_curated_packs()})
                elif path.startswith("/api/skills/detail/"):
                    sid = urllib.parse.unquote(path[len("/api/skills/detail/") :])
                    self._send_json(HTTPStatus.OK, store.get_skill_detail(sid))
                elif path.startswith("/api/mcp/servers/"):
                    name = urllib.parse.unquote(path[len("/api/mcp/servers/") :])
                    self._send_json(HTTPStatus.OK, store.get_mcp_server_detail(name))
                elif path == "/api/health":
                    self._send_json(HTTPStatus.OK, {"ok": True, "version": VERSION})
                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found."})
            except FileNotFoundError as exc:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

        def do_POST(self) -> None:
            if not self._verify_local_request(require_json_content_type=True):
                return
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            try:
                body = self._read_json_body()

                if path == "/api/skills/profiles":
                    name = str(body.get("name", ""))
                    skills = body.get("skills", [])
                    description = str(body.get("description", ""))
                    if not isinstance(skills, list):
                        raise ValueError("Expected 'skills' list.")
                    saved = store.save_skill_profile(name, skills, description)
                    activation = None
                    if body.get("activate"):
                        activation = store.activate_skill_profile(saved["name"])
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "saved": saved, "activation": activation, "state": self._full_state()},
                    )

                elif path == "/api/skills/profiles/merge":
                    name = str(body.get("name", ""))
                    sources = body.get("sources", [])
                    description = str(body.get("description", ""))
                    if not isinstance(sources, list):
                        raise ValueError("Expected 'sources' list.")
                    saved = store.merge_skill_profiles(name, [str(s) for s in sources], description)
                    activation = None
                    if body.get("activate"):
                        activation = store.activate_skill_profile(saved["name"])
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "saved": saved, "activation": activation, "state": self._full_state()},
                    )

                elif path == "/api/skills/profiles/activate":
                    name = str(body.get("name", ""))
                    res = store.activate_skill_profile(name)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "activation": res, "state": self._full_state()},
                    )

                elif path == "/api/skills/apply-instant":
                    skills = body.get("skills", [])
                    if not isinstance(skills, list):
                        raise ValueError("Expected 'skills' list.")
                    res = store.apply_instant_skills([str(s) for s in skills])
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "activation": res, "state": self._full_state()},
                    )

                elif path == "/api/skills/backups/restore":
                    backup_id = str(body.get("id", ""))
                    res = store.restore_skill_backup(backup_id)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "activation": res, "state": self._full_state()},
                    )

                elif path == "/api/skills/export-project":
                    project_dir = str(body.get("projectDir", ""))
                    skills = body.get("skills", [])
                    profile_name = str(body.get("profile", ""))
                    if not isinstance(skills, list):
                        raise ValueError("Expected 'skills' list.")
                    exported = store.export_skills_to_project(
                        project_dir, [str(s) for s in skills], profile_name
                    )
                    self._send_json(HTTPStatus.OK, {"ok": True, "exported": exported})

                elif path == "/api/packs/install":
                    pack_id = str(body.get("id", ""))
                    res = install_curated_pack(pack_id)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "install": res, "state": self._full_state()},
                    )

                elif path == "/api/mcp/profiles":
                    name = str(body.get("name", ""))
                    servers = body.get("servers", [])
                    if not isinstance(servers, list):
                        raise ValueError("Expected 'servers' list.")
                    saved = store.save_mcp_profile(name, [str(s) for s in servers])
                    activation = None
                    if body.get("activate"):
                        activation = store.activate_mcp_profile(saved["name"])
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "saved": saved, "activation": activation, "state": self._full_state()},
                    )

                elif path == "/api/mcp/profiles/activate":
                    name = str(body.get("name", ""))
                    res = store.activate_mcp_profile(name)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "activation": res, "state": self._full_state()},
                    )

                elif path == "/api/mcp/apply-instant":
                    servers = body.get("servers", [])
                    if not isinstance(servers, list):
                        raise ValueError("Expected 'servers' list.")
                    res = store.apply_instant_mcp([str(s) for s in servers])
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "activation": res, "state": self._full_state()},
                    )

                elif path == "/api/mcp/backups/restore":
                    backup_id = str(body.get("id", ""))
                    res = store.restore_mcp_backup(backup_id)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "activation": res, "state": self._full_state()},
                    )

                elif path == "/api/mcp/servers":
                    name = str(body.get("name", ""))
                    config = body.get("config", {})
                    saved = store.save_mcp_server(name, config)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "saved": saved, "state": self._full_state()},
                    )

                elif path == "/api/mcp/targets":
                    targets = body.get("targets", [])
                    if not isinstance(targets, list):
                        raise ValueError("Expected 'targets' list.")
                    saved = store.save_mcp_sync_targets([str(t) for t in targets])
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "targets": saved, "state": self._full_state()},
                    )

                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found."})

            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            except FileNotFoundError as exc:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
            except PermissionError as exc:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": f"Permission error: {exc}"})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

        def do_PUT(self) -> None:
            if not self._verify_local_request(require_json_content_type=True):
                return
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            try:
                body = self._read_json_body()
                if path.startswith("/api/skills/detail/"):
                    sid = urllib.parse.unquote(path[len("/api/skills/detail/") :])
                    content = str(body.get("content", ""))
                    detail = store.update_skill_md(sid, content)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "detail": detail, "state": self._full_state()},
                    )
                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found."})
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            except FileNotFoundError as exc:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
            except PermissionError as exc:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": f"Permission error: {exc}"})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

        def do_DELETE(self) -> None:
            if not self._verify_local_request(require_json_content_type=False):
                return
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            try:
                if path.startswith("/api/skills/profiles/"):
                    name = urllib.parse.unquote(path[len("/api/skills/profiles/") :])
                    store.delete_skill_profile(name)
                    self._send_json(HTTPStatus.OK, {"ok": True, "state": self._full_state()})
                elif path.startswith("/api/skills/library/"):
                    sid = urllib.parse.unquote(path[len("/api/skills/library/") :])
                    res = store.delete_skill(sid)
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "archived": res, "state": self._full_state()},
                    )
                elif path.startswith("/api/mcp/profiles/"):
                    name = urllib.parse.unquote(path[len("/api/mcp/profiles/") :])
                    store.delete_mcp_profile(name)
                    self._send_json(HTTPStatus.OK, {"ok": True, "state": self._full_state()})
                elif path.startswith("/api/mcp/servers/"):
                    name = urllib.parse.unquote(path[len("/api/mcp/servers/") :])
                    store.delete_mcp_server(name)
                    self._send_json(HTTPStatus.OK, {"ok": True, "state": self._full_state()})
                else:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found."})
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            except FileNotFoundError as exc:
                self._send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
            except PermissionError as exc:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": f"Permission error: {exc}"})
            except Exception as exc:
                self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    return SwitchUIHandler


def create_server(
    host: str = "127.0.0.1",
    port: int = 8765,
    home_dir: Path | None = None,
    edition: str = DEFAULT_EDITION,
) -> ThreadingHTTPServer:
    store = SwitchStore(home_dir=home_dir)
    store.ensure_initialized()
    clean_edition = "en" if str(edition).lower() == "en" else "tr"
    handler = make_handler(store, edition=clean_edition)
    return ThreadingHTTPServer((host, port), handler)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(
        prog="agent-loadouts",
        description="Agent Loadouts - Local Web Dashboard for AI Agent Skills & MCP Profiles",
    )
    parser.add_argument("--port", type=int, default=8765, help="Local port to bind (default: 8765)")
    parser.add_argument(
        "--edition",
        choices=["tr", "en"],
        default=DEFAULT_EDITION,
        help="UI edition: 'tr' (Turkish + EN term toggle) or 'en' (English-only)",
    )
    parser.add_argument("--no-open", action="store_true", help="Do not open browser automatically")
    parser.add_argument(
        "--doctor",
        action="store_true",
        help="Auto-initialize starter profiles if missing, print JSON health report, and exit",
    )
    parser.add_argument(
        "--list-packs",
        action="store_true",
        help="List curated upstream skill packs and install commands",
    )
    parser.add_argument("--version", action="version", version=f"agent-loadouts {VERSION}")
    args = parser.parse_args(argv)

    if args.doctor:
        store = SwitchStore()
        print(json.dumps(store.doctor_report(), indent=2, ensure_ascii=False))
        return 0

    if args.list_packs:
        print(json.dumps({"packs": get_curated_packs()}, indent=2, ensure_ascii=False))
        return 0

    try:
        server = create_server(host="127.0.0.1", port=args.port, edition=args.edition)
    except OSError as exc:
        print(f"Could not bind 127.0.0.1:{args.port} ({exc}). Try --port <other>.", file=sys.stderr)
        return 1

    actual_port = server.server_address[1]
    url = f"http://127.0.0.1:{actual_port}"

    print(f"Agent Loadouts v{VERSION} running at -> {url}")
    print("Press Ctrl+C to stop.")

    if not args.no_open:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nAgent Loadouts stopped.")
    finally:
        server.server_close()
    return 0


def main_tr() -> int:
    return main(["--edition", "tr", *sys.argv[1:]])


def main_en() -> int:
    return main(["--edition", "en", *sys.argv[1:]])


if __name__ == "__main__":
    raise SystemExit(main())
