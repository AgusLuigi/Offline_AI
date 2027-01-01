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
import sqlite3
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



def _load_root_start_ini(root_dir: Path) -> dict[str, Any]:
    """Reads optional `start.ini` from the workspace root for simple user configuration."""
    ini_path = root_dir / "start.ini"
    cfg = configparser.ConfigParser()
    if ini_path.is_file():
        with contextlib.suppress(Exception):
            cfg.read(ini_path, encoding="utf-8")
    return {
        "host": cfg.get("startup", "host", fallback="127.0.0.1").strip(),
        "port": cfg.getint("startup", "port", fallback=8765),
        "open_browser": cfg.getboolean("startup", "open_browser", fallback=True),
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
    hub_url = f"http://{open_host}:{port}/{landing_page.lstrip('/') or 'Container-Hub.html'}"
    workbench_url = f"http://{open_host}:{port}/ui/ki_agent_workbanch.html"

    # Delegate Ollama start/recovery strictly to 00a BulletproofOllamaGuardian (non-fatal if absent)
    try:
        guardian_cls = INTELLECT_LOADER.get_symbol("BulletproofOllamaGuardian")
        ol_res = guardian_cls.ensure_service_running(OLLAMA_BASE_URL)
        print(
            f"[Omni Segmented Starter] Ollama Guardian (00a): ok={ol_res.get('ok')} | "
            f"action={ol_res.get('action')} | reason={ol_res.get('reason')} | models={len(ol_res.get('models') or [])}",
            flush=True,
        )
        if not ol_res.get("ok") and ol_res.get("error"):
            print(f"[Omni Segmented Starter] [WARN] Ollama: {ol_res.get('error')}", flush=True)
    except Exception as g_exc:
        print(f"[Omni Segmented Starter] [WARN] 00a Ollama Guardian skipped: {g_exc}", flush=True)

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
        f"[Omni Segmented Starter] Ready: {len(INTELLECT_LOADER.loaded_notebooks)} runtime .ipynb lobes loaded | "
        f"Ollama={len(boot_info.get('ollama_project_models') or [])} | "
        f"Champions: Sprinter={champs.get('sprinter_fast_model')}, Reasoning={champs.get('deep_reasoning_model')}",
        flush=True,
    )

    INTELLECT_LOADER.get_symbol("GLOBAL_IDLE_DAEMON").start_background_thread()
    INTELLECT_LOADER.get_symbol("GLOBAL_GOAL_MICROSTEP_WORKER").ensure_started()
    handler_cls = INTELLECT_LOADER.get_symbol("WorkbenchBridgeHttpHandler")
    try:
        server = ThreadingHTTPServer((host, port), handler_cls)
    except OSError as bind_exc:
        print(
            f"[Omni Segmented Starter] Port {host}:{port} already in use ({bind_exc}). "
            f"Opening existing Hub URL if enabled: {hub_url}",
            flush=True,
        )
        if open_browser:
            with contextlib.suppress(Exception):
                webbrowser.open(hub_url)
        return

    print(
        f"[Omni Segmented Starter] Hub: {hub_url} | Workbench: {workbench_url} "
        f"| Starter: {ORCHESTRATOR_REL_PATH} | Root: {ANCHOR_PROJECT_ROOT}",
        flush=True,
    )
    if open_browser:
        timer = threading.Timer(0.6, lambda: webbrowser.open(hub_url))
        timer.daemon = True
        timer.start()
    if hide_console:
        hide_timer = threading.Timer(1.2, _hide_console_window_windows)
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
