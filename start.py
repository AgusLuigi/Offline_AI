#!/usr/bin/env python3
"""Universal Cross-Platform Launcher for Offline_AI (Windows, Linux, macOS, Android/Termux).

Reads `start.ini`, discovers the user's assigned or existing HTML surface (`Container-Hub.html`
or any custom UI), starts the segmented `.ipynb` server & opens the UI immediately in foreground
when an HTML UI exists, or launches Interactive Terminal Chat (`--chat`) when no HTML UI exists.
"""
from __future__ import annotations

import configparser
import contextlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import webbrowser
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent


def _discover_ui_surface(root: Path, preferred_landing: str) -> str | None:
    pref = preferred_landing.replace("\\", "/").lstrip("/")
    if pref and (root / pref).is_file():
        return pref
    root_htmls = sorted(root.glob("*.html"))
    if root_htmls:
        hub_like = [p for p in root_htmls if any(k in p.name.lower() for k in ("hub", "portal", "cockpit", "workspace", "studio"))]
        return (hub_like[0] if hub_like else root_htmls[0]).name
    ui_mod_json = root / "data" / "ui_modules.json"
    if ui_mod_json.is_file():
        with contextlib.suppress(Exception):
            raw_um = json.loads(ui_mod_json.read_text(encoding="utf-8"))
            mods = (raw_um.get("modules") if isinstance(raw_um, dict) else raw_um) or []
            for m in mods:
                if not isinstance(m, dict):
                    continue
                fn = str(m.get("relPath") or m.get("fileName") or "").strip().replace("\\", "/").lstrip("/")
                for cand in (fn, f"ui/{fn}"):
                    if cand and (root / cand).is_file():
                        return cand
    if (root / "ui").is_dir():
        htmls = sorted((root / "ui").glob("*.html"))
        if htmls:
            return f"ui/{htmls[0].name}"
    skip_dirs = {"temp", "notebooks", "logs", ".git", "knowledge", "src", "data", "__pycache__", "node_modules"}
    for sub in sorted(root.iterdir()):
        if sub.is_dir() and sub.name.lower() not in skip_dirs and not sub.name.startswith("."):
            sub_htmls = sorted(sub.rglob("*.html"))
            if sub_htmls:
                return sub_htmls[0].relative_to(root).as_posix()
    return None


def _read_ini() -> tuple[str, str, str]:
    """Returns `(env_name, starter_rel, effective_mode)` for backward-compatible callers and CLI."""
    cfg = _read_full_ini()
    return cfg["env_name"], cfg["starter_rel"], cfg["effective_mode"]


def _read_full_ini() -> dict[str, Any]:
    cfg = configparser.ConfigParser()
    ini_p = ROOT_DIR / "start.ini"
    if ini_p.is_file():
        cfg.read(ini_p, encoding="utf-8")
    env_name = cfg.get("environment", "conda_env", fallback="MaiOmni").strip()
    starter_rel = cfg.get("environment", "starter_script", fallback="src/agent/level_7_plus/myomni_orchestrator.py").strip()
    launch_mode = cfg.get("startup", "launch_mode", fallback="auto").strip().lower()
    host = cfg.get("startup", "host", fallback="127.0.0.1").strip()
    port = cfg.getint("startup", "port", fallback=8765)
    open_browser = cfg.getboolean("startup", "open_browser", fallback=True)
    https_enabled = cfg.getboolean("startup", "https_enabled", fallback=True)
    landing = cfg.get("startup", "landing_page", fallback="Container-Hub.html").strip().replace("\\", "/").lstrip("/")
    resolved_ui = _discover_ui_surface(ROOT_DIR, landing)
    has_ui = resolved_ui is not None
    effective_mode = "terminal" if ("--chat" in sys.argv or "--terminal" in sys.argv or launch_mode == "terminal" or not has_ui) else launch_mode
    return {
        "env_name": env_name,
        "starter_rel": starter_rel,
        "launch_mode": launch_mode,
        "effective_mode": effective_mode,
        "host": host,
        "port": port,
        "open_browser": open_browser,
        "https_enabled": https_enabled,
        "landing_page": landing,
        "resolved_ui": resolved_ui,
    }


def _find_env_python(env_name: str, windowless: bool) -> str:
    if env_name.lower() in Path(sys.executable).as_posix().lower():
        if windowless and os.name == "nt":
            pw = Path(sys.executable).with_name("pythonw.exe")
            if pw.is_file():
                return str(pw)
        return sys.executable

    home = Path.home()
    exe_names = ("pythonw.exe", "python.exe") if (os.name == "nt" and windowless) else (("python.exe",) if os.name == "nt" else ("bin/python3", "bin/python"))
    bases = [
        home / "miniconda3" / "envs" / env_name,
        home / "miniforge3" / "envs" / env_name,
        home / "anaconda3" / "envs" / env_name,
        Path(os.environ.get("LOCALAPPDATA", "")) / "miniconda3" / "envs" / env_name,
        Path("/opt/homebrew/Caskroom/miniconda/base/envs") / env_name,
        Path("/opt/conda/envs") / env_name,
    ]
    for b in bases:
        for en in exe_names:
            cand = b / en
            if cand.is_file():
                return str(cand)
    termux_py = Path(os.environ.get("PREFIX", "")) / "bin" / "python3"
    if termux_py.is_file():
        return str(termux_py)
    return sys.executable


def _open_ui_foreground(url: str) -> None:
    if os.name == "nt":
        with contextlib.suppress(Exception):
            os.startfile(url)  # type: ignore[attr-defined]
            return
    if os.environ.get("TERMUX_VERSION") or Path("/data/data/com.termux").is_dir():
        for cmd in (["termux-open-url", url], ["am", "start", "-a", "android.intent.action.VIEW", "-d", url]):
            if shutil.which(cmd[0]):
                with contextlib.suppress(Exception):
                    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
                    return
        return
    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        return
    with contextlib.suppress(Exception):
        webbrowser.open(url)


def _is_url_reachable(url: str, timeout: float = 0.4) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return int(resp.status) < 500
    except Exception:
        return False


def main() -> int:
    info = _read_full_ini()
    starter_abs = ROOT_DIR / info["starter_rel"]
    extra_args = sys.argv[1:]

    # 1) Terminal Chat mode (no HTML UI exists, or `launch_mode = terminal`, or `--chat` passed)
    if info["effective_mode"] == "terminal":
        py_bin = _find_env_python(info["env_name"], windowless=False)
        cmd = [py_bin, str(starter_abs), "--chat", *([a for a in extra_args if a not in ("--chat", "--terminal")])]
        return subprocess.call(cmd, cwd=tempfile.gettempdir())

    # If caller passed explicit one-shot CLI flags (`--prompt`, `--bootstrap-only`, `--init-clean-sql`), forward synchronously
    if any(a in extra_args for a in ("--prompt", "--query", "--bootstrap-only", "--init-clean-sql")):
        py_bin = _find_env_python(info["env_name"], windowless=False)
        return subprocess.call([py_bin, str(starter_abs), *extra_args], cwd=tempfile.gettempdir())

    # 2) Existing HTML UI mode (`Container-Hub.html` or assigned custom UI):
    open_host = "127.0.0.1" if info["host"] in ("0.0.0.0", "::") else info["host"]
    ui_rel = (info["resolved_ui"] or info["landing_page"] or "Container-Hub.html").lstrip("/")
    http_probe_url = f"http://{open_host}:{info['port']}/{ui_rel}"
    tls_status_url = f"http://{open_host}:{info['port']}/api/myomni/tls-status"
    tls_trust_url = f"http://{open_host}:{info['port']}/api/myomni/tls-trust"
    want_browser = bool(info["open_browser"] and "--no-browser" not in extra_args)

    def _resolve_best_ui_url() -> str:
        if not info.get("https_enabled", True):
            return http_probe_url
        with contextlib.suppress(Exception):
            with urllib.request.urlopen(tls_status_url, timeout=1.5) as r_tls:
                st = json.loads(r_tls.read().decode("utf-8", errors="replace"))
            if st.get("https_available"):
                if st.get("ca_trusted"):
                    return f"https://{open_host}:{info['port']}/{ui_rel}"
                # First interactive start on Windows: run standard CurrentUser Root CA prompt directly in foreground!
                if want_browser and os.name == "nt" and st.get("ca_cert_path") and Path(str(st["ca_cert_path"])).is_file():
                    subprocess.run(
                        ["certutil", "-user", "-addstore", "Root", str(st["ca_cert_path"])],
                        capture_output=True,
                        timeout=65.0,
                    )
                    with urllib.request.urlopen(tls_status_url, timeout=2.0) as r_re:
                        st_after = json.loads(r_re.read().decode("utf-8", errors="replace"))
                    if st_after.get("ca_trusted"):
                        return f"https://{open_host}:{info['port']}/{ui_rel}"
        return http_probe_url

    # If server is already listening on `host:port`, open UI immediately in foreground!
    if _is_url_reachable(http_probe_url, timeout=0.35):
        if want_browser:
            _open_ui_foreground(_resolve_best_ui_url())
        return 0

    # Spawn detached background server from OS temp dir (0 folder/log locks)
    if os.name == "nt":
        pyw_bin = _find_env_python(info["env_name"], windowless=True)
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen(
            [pyw_bin, str(starter_abs), "--serve", "--no-browser", *([a for a in extra_args if a not in ("--serve", "--no-browser")])],
            cwd=tempfile.gettempdir(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            creationflags=flags,
        )
    else:
        py_bin = _find_env_python(info["env_name"], windowless=False)
        subprocess.Popen(
            [py_bin, str(starter_abs), "--serve", "--no-browser", *([a for a in extra_args if a not in ("--serve", "--no-browser")])],
            cwd=tempfile.gettempdir(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            start_new_session=True,
        )

    # Wait briefly (<1s–5s) for HTTP/HTTPS server port bind, then open UI with foreground focus!
    for _ in range(55):
        if _is_url_reachable(http_probe_url, timeout=0.35):
            break
        time.sleep(0.15)

    if want_browser:
        _open_ui_foreground(_resolve_best_ui_url())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
