#!/usr/bin/env python3
"""MyOmni Level-7+ Pure Run Starter — Hot-Reload Loader for the Segmented `.ipynb` Intellect.

================================================================================
[AI_ARCHITECTURE_NOTE — STRICT ANTI-MONOLITH & ANTI-SPAGHETTI GOVERNANCE]
================================================================================
READ THIS BEFORE MODIFYING THIS FILE:

1. PURE STARTER ROLE (`src/agent/level_7_plus/myomni_orchestrator.py`):
   - This `.py` file is STRICTLY the lightweight process starter, workspace path
     resolver, flight-recorder log buffer, and hot-reload `.ipynb` module loader.
   - It MUST NEVER accumulate domain logic, SQL DDL tables, HTML/CSS/JS UI
     patchers, audio/TTS/STT/SIP engines, model downloaders, benchmark arenas,
     or hardcoded task-specific `if/elif` chains ("no code soup!").

2. SEGMENTED INTELLECT LAYER (`notebooks/level_7_plus/*.ipynb`):
   - All intelligence, heuristics, analyses, statistics, HTTP API handlers,
     historical SQL query consolidation, and self-evolving capabilities live
     modularly inside `# [ADDITIVE_EXTRACTED_RUNTIME_MODULE]` cells across:
       * `00b` -> Hardware sizing, Ollama/HuggingFace catalog & downloads
       * `00z` -> 11-table relational SQLite WAL memory & AST code normalizer
       * `01a` -> Approved knowledge retrieval & push-contract orchestration
       * `06a` -> Read-only CSV/TSV & user SQLite Pre-EDA inspector
       * `10a` -> 7-discipline specialist model arena, security guard & vision
       * `10c` -> SIP telephony receptionist & offline SAPI5 WAV synthesis
       * `10d` -> Idle roster drift monitor & background query consolidation
       * `10e` -> Mathematical Binary-Logit & conformal trinary sorter
       * `10f` -> Offline faster-whisper STT & ADB/Desktop screen capture
       * `10g` -> Live Butler dialog fast-lane & non-rigid micro-step worker
       * `10h` -> Backup-guarded HTML/ECMAScript UI & Echo-Guard patchers
       * `10i` -> Self-evolving capability router, local-Ollama sandbox
                  synthesizer, historical SQL learning & Warm Fast-Path engine

3. EXTENSION PROTOCOL FOR AI AGENTS:
   - To refine an existing capability: additively update its responsible
     `notebooks/level_7_plus/<id>_*.ipynb` notebook.
   - To introduce a new domain direction: create a new 6-Block `.ipynb` notebook
     in `notebooks/level_7_plus/` with statistics, >=3 embedded PNG charts, a
     `UnifiedPipelineStageEnvelopeGate` cell, and an optional
     `# [ADDITIVE_EXTRACTED_RUNTIME_MODULE]` cell. `SegmentedNotebookIntellectLoader`
     discovers and hot-reloads it automatically without editing this `.py` file!

4. STRICT EXTERNAL SUPERVISOR BRIDGE & HUMAN-ORIGIN BOUNDARY:
   - `src/agent/Antigraviti_talk_to_agent.py` is ONLY an external HTTP chat client
     for AI-in-the-Loop supervision. NEVER add domain/test workflows ("nodes") to it,
     and NEVER let the Offline_AI agent target, analyze, or modify it!
   - All Stage-3 query clustering, user-habit learning, and predictive UI features
     MUST filter `user_query` strictly to `query_origin = 'human_user'` (excluding
     `supervisor_bridge` test prompts) and work ONLY on `notebooks/level_7_plus/*.ipynb`,
     this starter, and the user's real UIs (`Container-Hub.html`, `ui/ki_agent_workbanch.html`,
     `finanz_cockpit/`, `trading_cockpit/`).
================================================================================
"""

from __future__ import annotations

import argparse
import configparser
import ast
import contextlib
import hashlib
import importlib.util
import json
import math
import mimetypes
import os
import platform
import re
import shutil
import socket
import sqlite3
import ssl
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import types
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import nbformat
import psutil
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError, CellTimeoutError


# ==============================================================================
# [SECTION 1 — WORKSPACE ANCHOR DISCOVERY & EPHEMERAL CACHE HYGIENE]
# Note for AI: Resolves canonical workspace directories (`knowledge/`, `notebooks/`,
# `data/`, `logs/`, `temp/`) via upward `src/` discovery and keeps root clean of `.pyc`.
# ==============================================================================

def resolve_anchor_root_via_src(script_file: Path) -> tuple[Path, Path]:
    """Ascends from `script_file` to the `src` folder and returns `(anchor_root, src_dir)`."""
    resolved = script_file.resolve()
    for parent in [resolved.parent, *resolved.parents]:
        if parent.name.lower() == "src":
            return parent.parent, parent
    return resolved.parent, resolved.parent


SCRIPT_FILE_PATH = Path(__file__).resolve()
ANCHOR_PROJECT_ROOT, ANCHOR_SRC_DIR = resolve_anchor_root_via_src(SCRIPT_FILE_PATH)
ORCHESTRATOR_REL_PATH = SCRIPT_FILE_PATH.relative_to(ANCHOR_PROJECT_ROOT).as_posix()
OLLAMA_BASE_URL = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")

_DEFAULT_TEMP_DIR = ANCHOR_PROJECT_ROOT / "temp"
os.environ.setdefault("RUFF_CACHE_DIR", str(_DEFAULT_TEMP_DIR / ".ruff_cache"))
os.environ.setdefault("MYPY_CACHE_DIR", str(_DEFAULT_TEMP_DIR / ".mypy_cache"))
_OS_PYCACHE_ROOT = Path(tempfile.gettempdir()) / "offline_ai_pycache"
os.environ["PYTHONPYCACHEPREFIX"] = str(_OS_PYCACHE_ROOT)
sys.pycache_prefix = str(_OS_PYCACHE_ROOT)

# Guard windowless `pythonw.exe` on Windows where `sys.stdout` / `sys.stderr` may be `None`
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

ACTIVE_RUNS_LOCK = threading.Lock()
ACTIVE_RUN_TRACES: dict[str, dict[str, Any]] = {}


_LAST_CACHE_HYGIENE_TS: float = 0.0


def relocate_ephemeral_tool_caches_to_temp(workspace_root: Path, temp_dir: Path, *, force: bool = False) -> None:
    """Relocates stray tool caches into `temp/`, debounced to avoid redundant SSD directory scans."""
    global _LAST_CACHE_HYGIENE_TS
    now_m = time.monotonic()
    if not force and _LAST_CACHE_HYGIENE_TS > 0.0 and (now_m - _LAST_CACHE_HYGIENE_TS) < 300.0:
        return
    _LAST_CACHE_HYGIENE_TS = now_m
    temp_dir.mkdir(parents=True, exist_ok=True)
    if (temp_dir / "pycache").is_dir():
        shutil.rmtree(temp_dir / "pycache", ignore_errors=True)
    for cache_name in (".ruff_cache", ".pytest_cache", ".mypy_cache", ".ipynb_checkpoints"):
        stray = workspace_root / cache_name
        if stray.is_dir():
            dest = temp_dir / cache_name
            if dest.exists():
                shutil.rmtree(dest, ignore_errors=True)
            with contextlib.suppress(OSError):
                shutil.move(str(stray), str(dest))
    src_dir = workspace_root / "src"
    if src_dir.is_dir():
        for pyc_dir in list(src_dir.rglob("__pycache__")):
            if pyc_dir.is_dir():
                rel_tag = "_".join(pyc_dir.relative_to(workspace_root).parts[:-1])
                dest_pyc = temp_dir / "pycache" / rel_tag
                dest_pyc.parent.mkdir(parents=True, exist_ok=True)
                if dest_pyc.exists():
                    shutil.rmtree(dest_pyc, ignore_errors=True)
                with contextlib.suppress(OSError):
                    shutil.move(str(pyc_dir), str(dest_pyc))


def resolve_project_directories(workspace_root: Path) -> dict[str, Path]:
    """Resolves canonical workspace directories without creating duplicate trees."""
    knowledge_root = workspace_root / "knowledge"
    knowledge_root.mkdir(parents=True, exist_ok=True)
    sql_subdirs = [d for d in sorted(knowledge_root.iterdir()) if d.is_dir() and "sql" in d.name.lower()]
    sql_memory_dir = sql_subdirs[0] if sql_subdirs else (knowledge_root / "knowledge_agent_hierarchical_routing_tree_sql")
    existing_dbs = sorted(sql_memory_dir.glob("*.db")) if sql_memory_dir.is_dir() else []
    sql_memory_db = existing_dbs[0] if existing_dbs else (sql_memory_dir / "knowledge_agent_routing_tree.db")

    nb_base = ANCHOR_PROJECT_ROOT / "notebooks"
    notebooks_dir = (nb_base / "level_7_plus") if (nb_base / "level_7_plus").is_dir() else nb_base

    data_dir = workspace_root / "data"
    logs_dir = workspace_root / "logs"
    temp_dir = workspace_root / "temp"
    for d in (data_dir / "models", logs_dir, temp_dir):
        d.mkdir(parents=True, exist_ok=True)

    relocate_ephemeral_tool_caches_to_temp(workspace_root, temp_dir)
    return {
        "workspace_root": workspace_root,
        "knowledge_root": knowledge_root,
        "sql_memory_dir": sql_memory_dir,
        "sql_memory_db": sql_memory_db,
        "notebooks_dir": notebooks_dir,
        "data_dir": data_dir,
        "logs_dir": logs_dir,
        "temp_dir": temp_dir,
    }


# ==============================================================================
# [SECTION 2 — CHRONOLOGICAL FLIGHT-RECORDER TRACE BUFFER]
# Note for AI: Pure observability transport writing `STEP_START` / `STEP_DONE`
# records to `logs/<stem>.log` and `temp/runs/think_<run_id>.jsonl`.
# ==============================================================================

class ChronologicalThinkTraceBuffer:
    """Streams chronological trace events to the UI and writes structured `.log` files in `logs/`."""

    def __init__(
        self,
        run_id: str,
        query: str,
        logs_dir: Path,
        *,
        query_id: str | None = None,
        temp_dir: Path | None = None,
    ) -> None:
        self.run_id = run_id
        self.query_id = query_id or f"QRY-{run_id}"
        self.query = query
        self.logs_dir = logs_dir
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.temp_runs_dir = (temp_dir or (self.logs_dir.parent / "temp")) / "runs"
        self.temp_runs_dir.mkdir(parents=True, exist_ok=True)
        self.orchestrator_stem = Path(__file__).stem
        self.orchestrator_log_path = self.logs_dir / f"{self.orchestrator_stem}.log"
        self.think_jsonl_path = self.temp_runs_dir / f"think_{run_id}.jsonl"
        self.pc_id = platform.node() or "OfflineAIHost"
        self.started_ns = time.perf_counter_ns()
        self.entries: list[dict[str, Any]] = []
        self._pending_orch_lines: list[str] = []
        self._pending_nb_lines: dict[str, list[str]] = {}
        self._pending_jsonl_lines: list[str] = []
        self._prev_hash = "0" * 64
        self._lock = threading.Lock()
        if "HardwareLongevityAndProductiveHandoverCoordinator" in INTELLECT_LOADER.namespace:
            INTELLECT_LOADER.namespace["HardwareLongevityAndProductiveHandoverCoordinator"].register_flush_barrier_callback(self.flush_to_disk)

    @staticmethod
    def _flight_stamp_now() -> str:
        n = datetime.now()
        return f"{n.year},{n.month:02d},{n.day:02d},{n.hour:02d},{n.minute:02d},{n.second:02d},{n.microsecond // 1000:03d}"

    def append(
        self,
        category: str,
        badge: str,
        message: str,
        *,
        level: str = "info",
        event_type: str | None = None,
        notebook_id: str | None = None,
        duration_ms: float | None = None,
        is_fallback: bool = False,
        mirror_to_notebook_log: bool = False,
        details: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            seq = len(self.entries) + 1
            elapsed_ms = round((time.perf_counter_ns() - self.started_ns) / 1e6, 2)
            ts_iso = datetime.now().isoformat(timespec="milliseconds")
            ts_short = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            flight_ts = self._flight_stamp_now()
            dur_val = round(duration_ms, 2) if duration_ms is not None else 0.0
            dur_suffix = f" ({duration_ms:.1f} ms)" if duration_ms is not None else ""
            mod_stem = notebook_id or self.orchestrator_stem

            resolved_event = event_type or (
                "STEP_ERROR" if level == "error"
                else "STEP_WARN" if (level == "warn" or is_fallback)
                else "STEP_START" if category.endswith("_START")
                else "STEP_DONE" if category.endswith(("_DONE", "_FINALIZED", "_OK"))
                else "STEP_ACTION"
            )

            nb_prefix = f"[{notebook_id}] " if notebook_id else f"[{self.orchestrator_stem}] "
            fb_prefix = "[FALLBACK] " if is_fallback and "FALLBACK" not in badge else ""
            formatted_line = f"[{ts_short} | +{elapsed_ms:.0f}ms] [{badge}] [{resolved_event}] {fb_prefix}{nb_prefix}{message}{dur_suffix}"

            clean_detail = " ".join(str(message).splitlines()).replace("|", "/")
            flight_line = (
                f"[{self.pc_id}]|[{flight_ts}]|[{category}]|"
                f"RUN_ID={self.run_id}|QUERY_ID={self.query_id}|EVENT={resolved_event}|"
                f"MODULE={mod_stem}|DETAIL={clean_detail}|DURATION_MS={dur_val:.2f}|ATTEMPT=1"
            )

            canonical = f"{self.run_id}|{seq}|{category}|{mod_stem}|{message}|{ts_iso}|{self._prev_hash}"
            entry_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            entry = {
                "seq": seq,
                "run_id": self.run_id,
                "query_id": self.query_id,
                "timestamp": ts_iso,
                "time_short": ts_short,
                "elapsed_ms": elapsed_ms,
                "category": category,
                "event_type": resolved_event,
                "badge": badge,
                "level": level,
                "is_fallback": is_fallback,
                "notebook_id": notebook_id,
                "module_or_notebook": mod_stem,
                "log_file_rel_path": f"logs/{mod_stem}.log",
                "duration_ms": dur_val if duration_ms is not None else None,
                "message": message,
                "formatted_line": formatted_line,
                "flight_log_line": flight_line,
                "details": details or {},
                "entry_hash": entry_hash[:16],
            }
            self._prev_hash = entry_hash
            self.entries.append(entry)

            self._pending_orch_lines.append(flight_line)
            if mirror_to_notebook_log and notebook_id:
                self._pending_nb_lines.setdefault(notebook_id, []).append(flight_line)
            self._pending_jsonl_lines.append(json.dumps(entry, ensure_ascii=False))
            if resolved_event == "STEP_ERROR" or category.endswith(("_FINALIZED", "_SCORECARD")):
                self._flush_locked()

            with ACTIVE_RUNS_LOCK:
                if self.run_id in ACTIVE_RUN_TRACES:
                    ACTIVE_RUN_TRACES[self.run_id]["logs"] = list(self.entries)
                    ACTIVE_RUN_TRACES[self.run_id]["steps"] = [e["formatted_line"] for e in self.entries]
                    ACTIVE_RUN_TRACES[self.run_id]["updated_at"] = ts_iso
            return entry

    def _flush_locked(self) -> None:
        if self._pending_orch_lines:
            with self.orchestrator_log_path.open("a", encoding="utf-8") as ofh:
                ofh.write("\n".join(self._pending_orch_lines) + "\n")
            self._pending_orch_lines.clear()
        for nb_id, lines in list(self._pending_nb_lines.items()):
            if lines:
                with (self.logs_dir / f"{nb_id}.log").open("a", encoding="utf-8") as nfh:
                    nfh.write("\n".join(lines) + "\n")
        self._pending_nb_lines.clear()
        if self._pending_jsonl_lines:
            with self.think_jsonl_path.open("a", encoding="utf-8") as tfh:
                tfh.write("\n".join(self._pending_jsonl_lines) + "\n")
            self._pending_jsonl_lines.clear()

    def flush_to_disk(self) -> None:
        with self._lock:
            self._flush_locked()

    def export_steps(self) -> list[str]:
        with self._lock:
            self._flush_locked()
            return [e["formatted_line"] for e in self.entries]

    def export_logs(self) -> list[dict[str, Any]]:
        with self._lock:
            self._flush_locked()
            return list(self.entries)


# ==============================================================================
# [SECTION 3 — HOT-RELOAD SEGMENTED NOTEBOOK INTELLECT LOADER]
# Note for AI: Dynamically discovers and compiles `# [ADDITIVE_EXTRACTED_RUNTIME_MODULE]`
# cells across `notebooks/level_7_plus/*.ipynb`. Whenever any notebook is updated
# or newly forged on disk, `refresh_if_changed()` hot-reloads it into RAM in <1ms.
# ==============================================================================

class SegmentedNotebookIntellectLoader:
    """Loads and hot-reloads modular runtime intellect cells directly from `notebooks/level_7_plus/*.ipynb`."""

    MODULE_TAG = "# [ADDITIVE_EXTRACTED_RUNTIME_MODULE]"

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root
        self._lock = threading.RLock()
        self._file_stamps: dict[str, tuple[int, int]] = {}
        self._last_scan_ts: float = 0.0
        self._last_dir_mtime_ns: int = 0
        self.loaded_notebooks: list[str] = []
        self._virtual_module = types.ModuleType("segmented_notebook_intellect")
        sys.modules["segmented_notebook_intellect"] = self._virtual_module
        self.namespace: dict[str, Any] = self._virtual_module.__dict__
        self.namespace.update({
            "__name__": "segmented_notebook_intellect",
            "SCRIPT_FILE_PATH": SCRIPT_FILE_PATH,
            "ANCHOR_PROJECT_ROOT": ANCHOR_PROJECT_ROOT,
            "ANCHOR_SRC_DIR": ANCHOR_SRC_DIR,
            "ORCHESTRATOR_REL_PATH": ORCHESTRATOR_REL_PATH,
            "OLLAMA_BASE_URL": OLLAMA_BASE_URL,
            "ACTIVE_RUNS_LOCK": ACTIVE_RUNS_LOCK,
            "ACTIVE_RUN_TRACES": ACTIVE_RUN_TRACES,
            "resolve_anchor_root_via_src": resolve_anchor_root_via_src,
            "relocate_ephemeral_tool_caches_to_temp": relocate_ephemeral_tool_caches_to_temp,
            "resolve_project_directories": resolve_project_directories,
            "ChronologicalThinkTraceBuffer": ChronologicalThinkTraceBuffer,
            "INTELLECT_LOADER": self,
            "ast": ast,
            "contextlib": contextlib,
            "hashlib": hashlib,
            "importlib": importlib,
            "json": json,
            "math": math,
            "mimetypes": mimetypes,
            "os": os,
            "platform": platform,
            "re": re,
            "shutil": shutil,
            "sqlite3": sqlite3,
            "subprocess": subprocess,
            "sys": sys,
            "tempfile": tempfile,
            "threading": threading,
            "time": time,
            "traceback": traceback,
            "urllib": urllib,
            "uuid": uuid,
            "Counter": Counter,
            "dataclass": dataclass,
            "datetime": datetime,
            "BaseHTTPRequestHandler": BaseHTTPRequestHandler,
            "ThreadingHTTPServer": ThreadingHTTPServer,
            "Path": Path,
            "Any": Any,
            "nbformat": nbformat,
            "psutil": psutil,
            "NotebookClient": NotebookClient,
            "CellExecutionError": CellExecutionError,
            "CellTimeoutError": CellTimeoutError,
        })

    def refresh_if_changed(self, notebooks_dir: Path | None = None, *, force: bool = False) -> list[str]:
        """Hot-reloads any modified or newly added `.ipynb` runtime intellect cell into `self.namespace`."""
        now_m = time.monotonic()
        if not force and self._file_stamps and (now_m - self._last_scan_ts) < 2.0:
            return []
        nb_dir = notebooks_dir or resolve_project_directories(self.project_root)["notebooks_dir"]
        if not nb_dir.is_dir():
            return []
        with self._lock:
            now_m = time.monotonic()
            if not force and self._file_stamps and (now_m - self._last_scan_ts) < 5.0:
                return []
            self._last_scan_ts = now_m
            try:
                dir_mtime = nb_dir.stat().st_mtime_ns
            except OSError:
                dir_mtime = 0
            if not force and self._file_stamps and dir_mtime > 0 and dir_mtime == self._last_dir_mtime_ns:
                return []
            self._last_dir_mtime_ns = dir_mtime
            reloaded: list[str] = []
            for nb_path in sorted(nb_dir.glob("*.ipynb")):
                try:
                    st = nb_path.stat()
                except OSError:
                    continue
                stamp = (st.st_mtime_ns, st.st_size)
                if self._file_stamps.get(nb_path.name) == stamp:
                    continue
                try:
                    raw_nb = nbformat.read(nb_path, as_version=4)
                    for cell in raw_nb.cells:
                        if cell.cell_type == "code" and cell.source.lstrip().startswith(self.MODULE_TAG):
                            compiled = compile("from __future__ import annotations\n" + cell.source, str(nb_path), "exec")
                            exec(compiled, self.namespace)
                            if nb_path.stem not in self.loaded_notebooks:
                                self.loaded_notebooks.append(nb_path.stem)
                            reloaded.append(nb_path.stem)
                    self._file_stamps[nb_path.name] = stamp
                except Exception as nb_exc:
                    print(f"[Omni Segmented Starter] [WARN] Hot-reload skipped for {nb_path.name}: {nb_exc}", flush=True)

            if "GLOBAL_GOAL_MICROSTEP_WORKER" not in self.namespace and "AsyncGoalMicroStepWorkerDaemon" in self.namespace:
                self.namespace["GLOBAL_GOAL_MICROSTEP_WORKER"] = self.namespace["AsyncGoalMicroStepWorkerDaemon"](ANCHOR_PROJECT_ROOT)
            if "GLOBAL_WORKBENCH_ORCHESTRATOR" not in self.namespace and "WorkbenchIntelligenceOrchestrator" in self.namespace:
                self.namespace["GLOBAL_WORKBENCH_ORCHESTRATOR"] = self.namespace["WorkbenchIntelligenceOrchestrator"]()
            if "GLOBAL_IDLE_DAEMON" not in self.namespace and "IdleAutonomousPreparationDaemon" in self.namespace:
                self.namespace["GLOBAL_IDLE_DAEMON"] = self.namespace["IdleAutonomousPreparationDaemon"](ANCHOR_PROJECT_ROOT)
            return reloaded

    def get_symbol(self, symbol_name: str) -> Any:
        """Resolves a class, function, or singleton from the hot-reloaded `.ipynb` segmented intellect."""
        self.refresh_if_changed()
        if symbol_name not in self.namespace:
            raise AttributeError(f"Symbol '{symbol_name}' not found in segmented .ipynb intellect ({self.loaded_notebooks}).")
        return self.namespace[symbol_name]


INTELLECT_LOADER = SegmentedNotebookIntellectLoader(ANCHOR_PROJECT_ROOT)


def __getattr__(name: str) -> Any:
    """PEP 562 transparent module-attribute delegation to the segmented `.ipynb` intellect."""
    return INTELLECT_LOADER.get_symbol(name)


# ==============================================================================
# [SECTION 4 — PURE CLI & HTTP SERVER STARTER]
# Note for AI: Starts the local server or single-shot CLI contract by delegating
# 100% of domain execution to `INTELLECT_LOADER` (`notebooks/level_7_plus/*.ipynb`).
# ==============================================================================

def _hide_console_window_windows() -> bool:
    """Hides the Windows CMD console window after the orchestrator finishes loading."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if hwnd:
            ctypes.windll.user32.ShowWindow(hwnd, 0)  # SW_HIDE
            return True
    except Exception:
        return False
    return False




def _open_url_cross_platform(url: str) -> bool:
    """Opens `url` across Windows (`os.startfile`), macOS, Linux desktop, and Android Termux (`termux-open-url` / `am`)."""
    if os.name == "nt":
        with contextlib.suppress(Exception):
            os.startfile(url)  # type: ignore[attr-defined]
            return True
    # Android Termux support
    if os.environ.get("TERMUX_VERSION") or Path("/data/data/com.termux").is_dir():
        for cmd in (["termux-open-url", url], ["am", "start", "-a", "android.intent.action.VIEW", "-d", url]):
            if shutil.which(cmd[0]):
                with contextlib.suppress(Exception):
                    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
                    return True
        return False
    # Headless Linux SSH without DISPLAY/WAYLAND -> cannot open GUI browser
    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        return False
    with contextlib.suppress(Exception):
        return bool(webbrowser.open(url))
    return False


def _discover_primary_ui_surface(workspace_root: Path, preferred_landing: str = "Container-Hub.html") -> str | None:
    """Checks whether a user-assigned, user-provided, or agent-built HTML surface exists on disk."""
    pref = preferred_landing.replace("\\", "/").lstrip("/")
    if pref and (workspace_root / pref).is_file():
        return pref
    root_htmls = sorted(workspace_root.glob("*.html"))
    if root_htmls:
        hub_like = [p for p in root_htmls if any(k in p.name.lower() for k in ("hub", "portal", "cockpit", "workspace", "studio"))]
        return (hub_like[0] if hub_like else root_htmls[0]).name
    ui_mod_json = workspace_root / "data" / "ui_modules.json"
    if ui_mod_json.is_file():
        with contextlib.suppress(Exception):
            raw_um = json.loads(ui_mod_json.read_text(encoding="utf-8"))
            mods = (raw_um.get("modules") if isinstance(raw_um, dict) else raw_um) or []
            for m in mods:
                if not isinstance(m, dict):
                    continue
                fn = str(m.get("relPath") or m.get("fileName") or "").strip().replace("\\", "/").lstrip("/")
                for cand in (fn, f"ui/{fn}"):
                    if cand and (workspace_root / cand).is_file():
                        return cand
    if (workspace_root / "ui").is_dir():
        htmls = sorted((workspace_root / "ui").glob("*.html"))
        if htmls:
            return f"ui/{htmls[0].name}"
    skip_dirs = {"temp", "notebooks", "logs", ".git", "knowledge", "src", "data", "__pycache__", "node_modules"}
    for sub in sorted(workspace_root.iterdir()):
        if sub.is_dir() and sub.name.lower() not in skip_dirs and not sub.name.startswith("."):
            sub_htmls = sorted(sub.rglob("*.html"))
            if sub_htmls:
                return sub_htmls[0].relative_to(workspace_root).as_posix()
    return None


def run_interactive_terminal_chat(host: str = "127.0.0.1", port: int = 8765, workspace_override: str = "") -> int:
    """Fundamental Cross-Platform Terminal Chat Mode (Windows CMD/PS, Linux, macOS, Android Termux).

    Boots the segmented `.ipynb` HTTP/Worker engine in a background daemon thread (or connects to an
    already-running local instance on `host:port`) and provides a live conversational Butler REPL
    from which the user can chat, approve SQL To-Do plans ('Los'), build a brand-new HTML UI on
    demand, or integrate into an existing `Container-Hub.html` + `ki_agent_workbanch.html` (`00za`).
    """
    ws_root = Path(workspace_override).resolve() if workspace_override and Path(workspace_override).is_dir() else ANCHOR_PROJECT_ROOT
    dirs = resolve_project_directories(ws_root)
    INTELLECT_LOADER.refresh_if_changed(dirs["notebooks_dir"], force=True)

    open_host = "127.0.0.1" if host in ("0.0.0.0", "::") else host
    base_url = f"http://{open_host}:{port}"

    # Ensure local server is running (either reuse existing or start background daemon thread)
    server_already_up = False
    with contextlib.suppress(Exception):
        with urllib.request.urlopen(f"{base_url}/api/myomni/todo-queue", timeout=1.5) as r:
            server_already_up = (r.status == 200)

    if not server_already_up:
        t_srv = threading.Thread(
            target=run_server,
            kwargs={"host": host, "port": port, "open_browser": False, "hide_console": False},
            name="TerminalModeBackgroundHttpBridge",
            daemon=True,
        )
        t_srv.start()
        for _ in range(40):
            time.sleep(0.35)
            with contextlib.suppress(Exception):
                with urllib.request.urlopen(f"{base_url}/api/myomni/todo-queue", timeout=1.2) as r:
                    if r.status == 200:
                        server_already_up = True
                        break

    ini_boot = _load_root_start_ini(ws_root)
    ui_rel = _discover_primary_ui_surface(ws_root, ini_boot["landing_page"])
    ui_status = f"{base_url}/{ui_rel}" if ui_rel else "Keine HTML-UI vorhanden (reiner Terminal-Modus — sag z. B. 'Ich würde gern auf einer HTML-Oberfläche mit dir chatten' oder '/ui MeineUI.html')"
    print("=" * 78, flush=True)
    print(f" Offline_AI — Interaktiver Terminal-Chat ({platform.system()} / {ws_root.name})", flush=True)
    print(f" Aktive Oberfläche : {ui_status}", flush=True)
    print(" Befehle           : normal schreiben | 'Los' = Entwürfe starten | '/ui [datei.html]' | '/status' | '/exit'", flush=True)
    print("=" * 78, flush=True)

    # Background completion notifier thread for finished SQL goals during Terminal Chat
    last_done_seen = -1

    def _poll_goal_completions() -> None:
        nonlocal last_done_seen
        while True:
            time.sleep(3.5)
            with contextlib.suppress(Exception):
                with urllib.request.urlopen(f"{base_url}/api/myomni/todo-queue", timeout=2.5) as r:
                    q = json.loads(r.read().decode("utf-8", errors="replace"))
                done_now = int((q.get("counts") or {}).get("DONE", 0))
                if last_done_seen >= 0 and done_now > last_done_seen and not q.get("worker_busy"):
                    latest_g = next((g for g in (q.get("goals") or []) if g.get("status") == "DONE"), None)
                    new_ui = _discover_primary_ui_surface(ws_root)
                    ui_hint = f" -> UI bereit unter: {base_url}/{new_ui}" if new_ui else ""
                    if latest_g:
                        print(f"\n[Hintergrund-Abschluss ✅ {latest_g.get('goal_id')}]: {str(latest_g.get('result_summary') or '')[:200]}{ui_hint}\nDu > ", end="", flush=True)
                last_done_seen = done_now

    threading.Thread(target=_poll_goal_completions, daemon=True).start()

    while True:
        try:
            user_in = input("Du > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[Offline_AI Terminal-Chat beendet.]", flush=True)
            return 0
        if not user_in:
            continue
        if user_in.lower() in ("/exit", "/quit", "exit", "quit", ":q"):
            print("[Offline_AI Terminal-Chat beendet.]", flush=True)
            return 0
        if user_in.lower() == "/status":
            with contextlib.suppress(Exception):
                with urllib.request.urlopen(f"{base_url}/api/myomni/todo-queue", timeout=5.0) as r:
                    q = json.loads(r.read().decode("utf-8", errors="replace"))
                print(f"Agent > SQL-Queue: {q.get('counts')} | Busy={q.get('worker_busy')}", flush=True)
            continue
        if user_in.lower().startswith("/ui"):
            arg_ui = user_in[3:].strip().strip('"').strip("'")
            if arg_ui:
                try:
                    req_assign = urllib.request.Request(
                        f"{base_url}/api/myomni/assign-ui",
                        data=json.dumps({"landing_page": arg_ui, "workspace_root": str(ws_root)}, ensure_ascii=False).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(req_assign, timeout=30.0) as r_as:
                        as_res = json.loads(r_as.read().decode("utf-8", errors="replace"))
                    if as_res.get("ok") and as_res.get("primary_surface"):
                        url = f"{base_url}/{as_res['primary_surface']}"
                        opened = _open_url_cross_platform(url)
                        print(
                            f"Agent > Oberfläche '{as_res['primary_surface']}' zugewiesen, 00za angepasst "
                            f"({as_res.get('forged_or_adapted_notebook')}) & in start.ini für jeden Start gespeichert! "
                            f"URL: {url} ({'im Browser geöffnet' if opened else 'bereit'})",
                            flush=True,
                        )
                    else:
                        print(f"Agent > Konnte Oberfläche '{arg_ui}' nicht zuweisen: {as_res}", flush=True)
                except Exception as exc_ui:
                    print(f"Agent [Fehler] > {exc_ui}", flush=True)
                continue
            cur_ini = _load_root_start_ini(ws_root)
            cur_ui = _discover_primary_ui_surface(ws_root, cur_ini["landing_page"])
            if cur_ui:
                url = f"{base_url}/{cur_ui}"
                opened = _open_url_cross_platform(url)
                print(f"Agent > Aktive Start-Oberfläche (start.ini): {url} ({'im Browser geöffnet' if opened else 'URL bereit'})", flush=True)
            else:
                print("Agent > Noch keine HTML-Oberfläche im Workspace gefunden. Nutze '/ui MeineOberflaeche.html' zum Zuweisen oder sag im Chat, wie ich deine HTML-Oberfläche bauen soll!", flush=True)
            continue

        payload = {
            "global_user_prompt": user_in,
            "user_language": "de",
            "target_workspace": {"root_name": ws_root.name, "target_path": str(ws_root)},
        }
        try:
            req = urllib.request.Request(
                f"{base_url}/api/myomni/orchestrate",
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=300.0) as resp:
                res = json.loads(resp.read().decode("utf-8", errors="replace"))
            print(f"Agent > {res.get('response') or ''}\n", flush=True)
        except Exception as exc:
            print(f"Agent [Fehler] > {exc}\n", flush=True)


class DualProtocolTlsThreadingHTTPServer(ThreadingHTTPServer):
    """Serves BOTH HTTPS (TLS 1.2/1.3) and plain HTTP simultaneously on the same port (`8765`)
    by peeking the first incoming TCP byte (`0x16` = TLS ClientHello)."""

    daemon_threads = True

    def __init__(self, server_address: tuple[str, int], handler_cls: Any, ssl_context: ssl.SSLContext | None = None) -> None:
        self.ssl_context = ssl_context
        super().__init__(server_address, handler_cls)

    def process_request_thread(self, request: Any, client_address: Any) -> None:
        conn = request
        if self.ssl_context is not None:
            try:
                prev_timeout = conn.gettimeout()
                conn.settimeout(2.5)
                first_byte = conn.recv(1, socket.MSG_PEEK)
                conn.settimeout(prev_timeout)
                if first_byte == b"\x16":
                    conn = self.ssl_context.wrap_socket(conn, server_side=True)
            except Exception:
                with contextlib.suppress(Exception):
                    self.shutdown_request(conn)
                return
        super().process_request_thread(conn, client_address)


def _load_root_start_ini(root_dir: Path) -> dict[str, Any]:
    """Reads optional `start.ini` from the workspace root for simple user configuration."""
    ini_path = root_dir / "start.ini"
    cfg = configparser.ConfigParser()
    if ini_path.is_file():
        with contextlib.suppress(Exception):
            cfg.read(ini_path, encoding="utf-8")
    return {
        "launch_mode": cfg.get("startup", "launch_mode", fallback="auto").strip().lower(),
        "host": cfg.get("startup", "host", fallback="127.0.0.1").strip(),
        "port": cfg.getint("startup", "port", fallback=8765),
        "open_browser": cfg.getboolean("startup", "open_browser", fallback=True),
        "https_enabled": cfg.getboolean("startup", "https_enabled", fallback=True),
        "landing_page": cfg.get("startup", "landing_page", fallback="Container-Hub.html").strip().lstrip("/"),
        "hide_console": cfg.getboolean("startup", "hide_console", fallback=True),
        "autostart_on_os_boot": cfg.getboolean("startup", "autostart_on_os_boot", fallback=False),
        "ollama_url": cfg.get("environment", "ollama_url", fallback="").strip(),
    }


def run_server(
    host: str = "127.0.0.1",
    port: int = 8765,
    open_browser: bool = False,
    hide_console: bool = False,
    landing_page: str = "Container-Hub.html",
) -> None:
    """Boots the segmented `.ipynb` intellect, Ollama guardian (`00a`), background daemons, and HTTP bridge."""
    dirs = resolve_project_directories(ANCHOR_PROJECT_ROOT)
    INTELLECT_LOADER.refresh_if_changed(dirs["notebooks_dir"], force=True)
    open_host = "127.0.0.1" if host in ("0.0.0.0", "::") else host
    resolved_landing = _discover_primary_ui_surface(ANCHOR_PROJECT_ROOT, landing_page)
    if resolved_landing:
        pref_clean = landing_page.replace("\\", "/").lstrip("/")
        nb_00za_present = any(dirs["notebooks_dir"].glob("00za*.ipynb"))
        needs_foreign_00za_sync = (
            not nb_00za_present
            or resolved_landing.lower() != pref_clean.lower()
            or (
                Path(resolved_landing).name.lower() != "container-hub.html"
                and (ANCHOR_PROJECT_ROOT / resolved_landing).is_file()
                and 'id="omni-00za-universal-bridge-js"' not in (ANCHOR_PROJECT_ROOT / resolved_landing).read_text(encoding="utf-8", errors="replace")
            )
        )
        if needs_foreign_00za_sync and "UniversalCustomUi00zaForge10b" in INTELLECT_LOADER.namespace:
            with contextlib.suppress(Exception):
                forge_cls = INTELLECT_LOADER.namespace["UniversalCustomUi00zaForge10b"]
                forge_out = forge_cls.forge_or_adapt_00za_for_user_ui(
                    ANCHOR_PROJECT_ROOT,
                    primary_rel_path=resolved_landing,
                    persist_startup_assignment=True,
                )
                if forge_out.get("primary_surface"):
                    resolved_landing = str(forge_out["primary_surface"])
    active_page = (resolved_landing or landing_page.lstrip("/") or "Container-Hub.html")
    ssl_ctx: ssl.SSLContext | None = None
    ca_trusted = False
    ini_live = _load_root_start_ini(ANCHOR_PROJECT_ROOT)
    if ini_live.get("https_enabled", True) and "LocalTlsCertificateGuardian" in INTELLECT_LOADER.namespace:
        with contextlib.suppress(Exception):
            tls_cls = INTELLECT_LOADER.namespace["LocalTlsCertificateGuardian"]
            ssl_ctx = tls_cls.build_ssl_context()
            tls_st = tls_cls.get_tls_status()
            ca_trusted = bool(tls_st.get("ca_trusted"))
    scheme = "https" if (ssl_ctx is not None and ca_trusted) else "http"
    hub_url = f"{scheme}://{open_host}:{port}/{active_page}"
    workbench_url = f"{scheme}://{open_host}:{port}/ui/ki_agent_workbanch.html"

    # Bind Dual-Protocol HTTPS+HTTP server FIRST (<0.6s) so the existing UI opens immediately!
    handler_cls = INTELLECT_LOADER.get_symbol("WorkbenchBridgeHttpHandler")
    try:
        server = DualProtocolTlsThreadingHTTPServer((host, port), handler_cls, ssl_context=ssl_ctx)
    except OSError as bind_exc:
        print(
            f"[Omni Segmented Starter] Port {host}:{port} already in use ({bind_exc}). "
            f"Opening existing UI URL if enabled: {hub_url}",
            flush=True,
        )
        if open_browser:
            with contextlib.suppress(Exception):
                _open_url_cross_platform(hub_url)
        return

    def _background_post_bind_warmup() -> None:
        try:
            guardian_cls = INTELLECT_LOADER.get_symbol("BulletproofOllamaGuardian")
            ol_res = guardian_cls.ensure_service_running(OLLAMA_BASE_URL)
            print(
                f"[Omni Segmented Starter] Ollama Guardian (00a): ok={ol_res.get('ok')} | "
                f"action={ol_res.get('action')} | reason={ol_res.get('reason')} | models={len(ol_res.get('models') or [])}",
                flush=True,
            )
        except Exception as g_exc:
            print(f"[Omni Segmented Starter] [WARN] 00a Ollama Guardian skipped: {g_exc}", flush=True)

        with contextlib.suppress(Exception):
            INTELLECT_LOADER.get_symbol("GLOBAL_IDLE_DAEMON").start_background_thread()
        with contextlib.suppress(Exception):
            INTELLECT_LOADER.get_symbol("GLOBAL_GOAL_MICROSTEP_WORKER").ensure_started()

        try:
            boot_trace = ChronologicalThinkTraceBuffer("FIRST-RUN-BOOT", "startup_model_qualification", dirs["logs_dir"])
            qualifier_cls = INTELLECT_LOADER.get_symbol("DataModelsHardwareQualifier")
            boot_info = qualifier_cls.bootstrap_first_run_if_needed(
                workspace_root=ANCHOR_PROJECT_ROOT,
                data_dir=dirs["data_dir"],
                temp_dir=dirs["temp_dir"],
                logs_dir=dirs["logs_dir"],
                trace=boot_trace,
            )
            champs = boot_info.get("champions") or {}
            print(
                f"[Omni Segmented Starter] Warmup Ready: {len(INTELLECT_LOADER.loaded_notebooks)} runtime .ipynb lobes | "
                f"Ollama={len(boot_info.get('ollama_project_models') or [])} | "
                f"Champions: Sprinter={champs.get('sprinter_fast_model')}, Reasoning={champs.get('deep_reasoning_model')}",
                flush=True,
            )
        except Exception as q_exc:
            print(f"[Omni Segmented Starter] [WARN] Background model qualification skipped: {q_exc}", flush=True)

    threading.Thread(target=_background_post_bind_warmup, name="OmniPostBindWarmup", daemon=True).start()

    print(
        f"[Omni Segmented Starter] UI Ready: {hub_url} | Workbench: {workbench_url} "
        f"| Starter: {ORCHESTRATOR_REL_PATH} | Root: {ANCHOR_PROJECT_ROOT}",
        flush=True,
    )
    if open_browser:
        timer = threading.Timer(0.25, lambda: _open_url_cross_platform(hub_url))
        timer.daemon = True
        timer.start()
    if hide_console:
        hide_timer = threading.Timer(0.8, _hide_console_window_windows)
        hide_timer.daemon = True
        hide_timer.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main() -> int:
    """CLI entry point for the pure run starter."""
    parser = argparse.ArgumentParser(description="MyOmni Pure Starter — Segmented .ipynb Intellect Runner")
    parser.add_argument("--serve", action="store_true", help="Start HTTP bridge backed by segmented .ipynb modules")
    parser.add_argument("--chat", "--terminal", dest="chat", action="store_true", help="Start interactive cross-platform Terminal Chat REPL")
    parser.add_argument("--no-browser", action="store_true", help="Do not automatically open Container-Hub.html on start")
    parser.add_argument("--show-console", action="store_true", help="Keep the Windows CMD console visible after startup")
    parser.add_argument("--bootstrap-only", action="store_true", help="Run model provisioning & qualification via 00b")
    parser.add_argument("--init-clean-sql", action="store_true", help="Initialize or verify relational SQL memory via 00z")
    ini_cfg = _load_root_start_ini(ANCHOR_PROJECT_ROOT)
    if os.name == "nt" and not ini_cfg["autostart_on_os_boot"]:
        _stray_vbs = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup" / "Offline_AI_MyOmni_Autostart.vbs"
        if _stray_vbs.is_file():
            with contextlib.suppress(OSError):
                _stray_vbs.unlink()
    if ini_cfg["ollama_url"] and "OLLAMA_HOST" not in os.environ:
        global OLLAMA_BASE_URL
        OLLAMA_BASE_URL = ini_cfg["ollama_url"].rstrip("/")
        INTELLECT_LOADER.namespace["OLLAMA_BASE_URL"] = OLLAMA_BASE_URL
    parser.add_argument("--host", default=ini_cfg["host"])
    parser.add_argument("--port", type=int, default=ini_cfg["port"])
    parser.add_argument("--prompt", "--query", dest="prompt", help="Execute a single GLOBAL_USER_PROMPT via CLI")
    parser.add_argument("--workspace", default="", help="Target workspace path")
    parser.add_argument("--active-folder", default="")
    parser.add_argument("--selected-files", nargs="*", default=[])
    parser.add_argument("--execution-depth", choices=("operational", "full_benchmark"), default="operational")
    parser.add_argument("--retry", action="store_true")
    args = parser.parse_args()

    dirs = resolve_project_directories(ANCHOR_PROJECT_ROOT)
    INTELLECT_LOADER.refresh_if_changed(dirs["notebooks_dir"])

    if args.init_clean_sql:
        dirs["sql_memory_dir"].mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(str(dirs["sql_memory_db"]), timeout=15.0)) as conn, conn:
            conn.execute("PRAGMA journal_mode=WAL;")
        mem_cls = INTELLECT_LOADER.get_symbol("SqlLongTermMemoryAndSelfLearningEngine")
        mem = mem_cls(dirs["sql_memory_db"], dirs["temp_dir"], ANCHOR_PROJECT_ROOT)
        print(json.dumps(mem.get_dashboard_stats(), indent=2, ensure_ascii=False))
        return 0

    if args.bootstrap_only:
        boot_trace = ChronologicalThinkTraceBuffer("FIRST-RUN-BOOT", "cli_bootstrap_models", dirs["logs_dir"])
        qualifier_cls = INTELLECT_LOADER.get_symbol("DataModelsHardwareQualifier")
        summary = qualifier_cls.bootstrap_first_run_if_needed(
            workspace_root=ANCHOR_PROJECT_ROOT,
            data_dir=dirs["data_dir"],
            temp_dir=dirs["temp_dir"],
            logs_dir=dirs["logs_dir"],
            trace=boot_trace,
        )
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    if args.serve:
        run_server(
            host=args.host,
            port=args.port,
            open_browser=(False if args.no_browser else ini_cfg["open_browser"]),
            hide_console=(False if args.show_console else ini_cfg["hide_console"]),
            landing_page=ini_cfg["landing_page"],
        )
        return 0

    if args.prompt:
        payload: dict[str, Any] = {
            "global_user_prompt": args.prompt,
            "execution_depth": args.execution_depth,
            "is_retry_or_correction": args.retry,
        }
        if args.workspace or args.active_folder or args.selected_files:
            payload["target_workspace"] = {
                "target_path": args.workspace or str(ANCHOR_PROJECT_ROOT),
                "root_name": Path(args.workspace).name if args.workspace else ANCHOR_PROJECT_ROOT.name,
                "active_folder": args.active_folder,
                "selected_files": args.selected_files,
            }
        orchestrator = INTELLECT_LOADER.get_symbol("GLOBAL_WORKBENCH_ORCHESTRATOR")
        out = orchestrator.execute_push_contract(payload)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0 if out.get("ok") else 1

    if args.chat:
        return run_interactive_terminal_chat(host=args.host, port=args.port, workspace_override=args.workspace)

    # Auto-detect whether HTML UI exists; if `launch_mode == 'terminal'` or NO HTML UI exists yet, boot Terminal Chat!
    effective_ws = Path(args.workspace).resolve() if args.workspace and Path(args.workspace).is_dir() else ANCHOR_PROJECT_ROOT
    discovered_ui = _discover_primary_ui_surface(effective_ws, ini_cfg['landing_page'])
    if ini_cfg['launch_mode'] == 'terminal' or (ini_cfg['launch_mode'] == 'auto' and discovered_ui is None):
        return run_interactive_terminal_chat(host=args.host, port=args.port, workspace_override=args.workspace)

    # Zero-arg launch (e.g. double-clicking myomni_orchestrator.py): start server & open Container-Hub.html
    run_server(
            host=args.host,
            port=args.port,
            open_browser=(False if args.no_browser else ini_cfg["open_browser"]),
            hide_console=(False if args.show_console else ini_cfg["hide_console"]),
            landing_page=ini_cfg["landing_page"],
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
