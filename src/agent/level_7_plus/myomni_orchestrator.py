#!/usr/bin/env python3
"""MyOmni / Level-7+ Orchestrator — Central Intelligence Bridge for `ui/ki_agent_workbanch.html`.

Architecture & Strict Directory Separation:
- `src/` (`src/agent/level_7_plus/myomni_orchestrator.py`):
    Upward tree-search anchor (`src` -> `<project_root>`). Discovers `<project_root>/notebooks/level_7_plus/*.ipynb`
    dynamically in numerical order without modifying `.ipynb` files on disk.
- `target_workspace` (decoupled per-run workspace passed by `ki_agent_workbanch.html`):
    Strict path-containment isolation; never scatters caches or creates stray directories.
- `knowlage/` (or `knowledge/`):
    1) Single Source of SQL Long-Term Memory (`knowlage/<sql_dir>/knowledge_agent_routing_tree.db`) for
       routing weights, density-triggered consolidation, and error-prioritized countermeasures.
    2) Approved Owner Statement Library: all non-SQL text/document files inside `knowlage/` outside `<sql_dir>/`.
- `data/`:
    User datasets (`CSV`, `TSV`, `XLSX`, `JSON`) + model repositories (`data/models/huggingface/`, `data/models/ollama/`)
    with hardware sizing, auto-download readiness, and competitive pre-run model qualification.
- `logs/`:
    Permanent execution & `Think` audit logs (`logs/think_<run_id>.jsonl`, `logs/run_<run_id>.json`, `logs/orchestrator_audit.log`).
- `temp/`:
    SOLE location for all provisional files: UI push-context snapshots, runtime envelopes, model qualification caches,
    synthesized provisional code/notebook drafts, and `.bak` rollback snapshots. Safe to wipe anytime.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import hashlib
import importlib.util
import json
import math
import mimetypes
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import nbformat
import psutil
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError, CellTimeoutError


def resolve_anchor_root_via_src(script_file: Path) -> tuple[Path, Path]:
    """Ascends from `script_file` to the `src` anchor folder and returns `(anchor_root, src_dir)`."""
    resolved = script_file.resolve()
    for parent in [resolved.parent, *resolved.parents]:
        if parent.name.lower() == "src":
            return parent.parent, parent
    return resolved.parent, resolved.parent


SCRIPT_FILE_PATH = Path(__file__).resolve()
ANCHOR_PROJECT_ROOT, ANCHOR_SRC_DIR = resolve_anchor_root_via_src(SCRIPT_FILE_PATH)
ORCHESTRATOR_REL_PATH = SCRIPT_FILE_PATH.relative_to(ANCHOR_PROJECT_ROOT).as_posix()
OLLAMA_BASE_URL = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")

ACTIVE_RUNS_LOCK = threading.Lock()
ACTIVE_RUN_TRACES: dict[str, dict[str, Any]] = {}


def resolve_project_directories(workspace_root: Path) -> dict[str, Path]:
    """Resolves canonical directories without creating duplicate folders."""
    # Prefer existing `knowlage/` if present on disk, otherwise `knowledge/`
    if (workspace_root / "knowlage").is_dir():
        knowledge_root = workspace_root / "knowlage"
    elif (workspace_root / "knowledge").is_dir():
        knowledge_root = workspace_root / "knowledge"
    else:
        knowledge_root = workspace_root / "knowlage"

    # Locate the single SQL subfolder inside `knowlage/` / `knowledge/`
    sql_subdirs = [
        d for d in sorted(knowledge_root.iterdir()) if d.is_dir() and "sql" in d.name.lower()
    ] if knowledge_root.is_dir() else []
    sql_memory_dir = (
        sql_subdirs[0]
        if sql_subdirs
        else (knowledge_root / "knowledge_agent_hierarchical_routing_tree_sql")
    )
    existing_dbs = sorted(sql_memory_dir.glob("*.db")) if sql_memory_dir.is_dir() else []
    sql_memory_db = existing_dbs[0] if existing_dbs else (sql_memory_dir / "knowledge_agent_routing_tree.db")

    # Locate numbered notebooks directory (`notebooks/level_7_plus/` or `notebooks/level7plus/` or `notebooks/`)
    nb_base = ANCHOR_PROJECT_ROOT / "notebooks"
    if (nb_base / "level_7_plus").is_dir():
        notebooks_dir = nb_base / "level_7_plus"
    elif (nb_base / "level7plus").is_dir():
        notebooks_dir = nb_base / "level7plus"
    else:
        notebooks_dir = nb_base

    data_dir = workspace_root / "data"
    logs_dir = workspace_root / "logs"
    temp_dir = workspace_root / "temp"

    for d in (sql_memory_dir, data_dir / "models", logs_dir, temp_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Seed single SQL DB once from `_quarantaene/` if not yet materialized
    if not sql_memory_db.is_file():
        quar_candidates = list((ANCHOR_PROJECT_ROOT / "_quarantaene").rglob("knowledge_agent_routing_tree.db")) if (
            ANCHOR_PROJECT_ROOT / "_quarantaene"
        ).is_dir() else []
        if quar_candidates:
            shutil.copy2(quar_candidates[0], sql_memory_db)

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


@dataclass(frozen=True)
class NotebookStageDescriptor:
    """Metadata descriptor for dynamic stochastic notebook selection."""

    prefix: str
    role_summary: str
    keywords: tuple[str, ...]
    file_extensions: tuple[str, ...]
    folder_hints: tuple[str, ...]
    required_packages: tuple[str, ...] = ()
    base_prior: float = 0.08
    core_intent_anchor: bool = False


STAGE_PREFIX_METADATA: dict[str, NotebookStageDescriptor] = {
    "00a": NotebookStageDescriptor(
        "00a",
        "Base environment diagnostics, Conda PATH verification & Ollama service guardian",
        ("install", "installation", "setup", "ollama", "starten", "daemon", "service", "umgebung", "conda", "maiomni"),
        (".bat", ".ps1", ".sh", ".yml"),
        ("scripts",),
    ),
    "00b": NotebookStageDescriptor(
        "00b",
        "Model catalog discovery, SHA-256 download routing (`data/models/`) & autostart check",
        ("modell", "model", "download", "herunterladen", "huggingface", "gguf", "onnx", "autostart", "plattform"),
        (".gguf", ".onnx"),
        ("models", "data/models"),
    ),
    "01a": NotebookStageDescriptor(
        "01a",
        "Deterministic user-intent extraction, domain enrichment & Definition-of-Done check",
        ("intent", "ziel", "wissen", "knowledge", "knowlage", "fachbegriff", "anfrage", "dokument"),
        (".pdf", ".docx", ".md", ".txt", ".xml"),
        ("docs", "data", "knowlage", "knowledge"),
        base_prior=0.92,
        core_intent_anchor=True,
    ),
    "01b": NotebookStageDescriptor(
        "01b",
        "Context-sensitive stopword compression with protected negation/condition whitelist",
        ("nicht", "kein", "keine", "ohne", "niemals", "außer", "nur", "wenn", "falls", "besser", "stopword", "negation", "not", "without", "never"),
        (),
        ("prompts",),
        base_prior=0.22,
    ),
    "02": NotebookStageDescriptor(
        "02",
        "Work-package decomposition, dependency DAG planning & hardware-adaptive multi-LLM sizing",
        ("plan", "planung", "architektur", "schritte", "roadmap", "arbeitspaket", "dag", "strategie", "projektplan", "konzept"),
        (),
        ("docs", "src"),
        base_prior=0.14,
    ),
    "03a": NotebookStageDescriptor(
        "03a",
        "Encapsulated tool execution, 9-domain privacy/intrusion audit & I/O contract check",
        ("werkzeug", "tool", "ausführen", "cli", "dateizugriff", "dsgvo", "privacy", "privatsphäre", "sicherheit", "audit"),
        (".json", ".yaml", ".toml"),
        ("src", "scripts"),
    ),
    "03b": NotebookStageDescriptor(
        "03b",
        "Tool latency/throughput lab, UCB1 selection & empirical task-to-model routing matrix",
        ("benchmark", "latenz", "durchsatz", "geschwindigkeit", "optimier", "vergleich", "a/b", "performance"),
        (),
        ("logs",),
    ),
    "04": NotebookStageDescriptor(
        "04",
        "Recursive QA gates, AST code verification, regression suite & 5-stage repair loop",
        ("qa", "qualität", "reparatur", "repair", "fix", "bug", "fehler", "test", "prüfung", "validier", "syntax"),
        (".py", ".ipynb"),
        ("tests", "src", "notebooks"),
    ),
    "05a": NotebookStageDescriptor(
        "05a",
        "SQLite & XML knowledge studio, SQL routing inspection & schema query synthesis",
        ("sql", "sqlite", "datenbank", "database", "tabelle", "select", "query", "xml", "schema", "spalte"),
        (".sql", ".db", ".sqlite", ".xml"),
        ("knowlage", "knowledge", "data"),
    ),
    "05b": NotebookStageDescriptor(
        "05b",
        "Hardened Docker container configuration, rootless isolation & multi-tenant cockpit",
        ("docker", "dockerfile", "container", "compose", "image", "isolation", "rootless", "port", "deployment"),
        ("dockerfile", ".dockerfile"),
        ("docker",),
    ),
    "05c": NotebookStageDescriptor(
        "05c",
        "Interactive IDE diagnostics, offline voice/STT bridge & market/repair analytics hub",
        ("audio", "sprache", "voice", "stt", "mikrofon", "ide", "analytics", "transkript", "trading", "markt"),
        (".wav", ".mp3", ".ogg", ".m4a"),
        ("audio", "ui"),
    ),
    "06a": NotebookStageDescriptor(
        "06a",
        "Automated Pre-EDA profiling, missingness/outlier detection & semantic column typing",
        ("eda", "pre-eda", "statistik", "ausreißer", "missing", "nullwerte", "datensatz", "dataset", "profil", "csv", "excel"),
        (".csv", ".tsv", ".xlsx", ".xls", ".parquet"),
        ("data",),
        required_packages=("pandas",),
    ),
    "06b": NotebookStageDescriptor(
        "06b",
        "Tabular live loader, Pandas aggregation/visualization & ephemeral cache-hygiene think log",
        ("pandas", "dataframe", "diagramm", "chart", "plot", "visualisier", "umsatz", "summe", "durchschnitt", "kpi", "depot", "finanz", "konto"),
        (".csv", ".xlsx", ".parquet"),
        ("data", "ui"),
        required_packages=("pandas",),
    ),
    "06c": NotebookStageDescriptor(
        "06c",
        "Offline postal/address cascade normalization, LOR district mapping & spatial check",
        ("adresse", "plz", "postleitzahl", "stadt", "berlin", "alexanderplatz", "geolocator", "koordinaten", "lor", "standort"),
        (".geojson", ".kml"),
        ("data",),
    ),
    "06d": NotebookStageDescriptor(
        "06d",
        "Workbench code-editor inspection, UI support triage & safe notebook cell structuring",
        ("workbench", "editor", "oberfläche", "ui", "button", "explorer", "ordner", "triage", "codemirror", "html", "cockpit"),
        (".html", ".css", ".js"),
        ("ui", "src", "notebooks"),
    ),
    "06e": NotebookStageDescriptor(
        "06e",
        "Mixture-of-Agents synthesis, dual security guard LLMs & sprinter model routing",
        ("moa", "ensemble", "llama-guard", "guardian", "security", "schutz", "parallel", "iq"),
        (),
        ("data/models",),
    ),
    "06f": NotebookStageDescriptor(
        "06f",
        "Versioned `.bak` snapshot creation in `temp/`, SQLite checkpointing & rollback gate",
        ("backup", "rollback", "snapshot", "zurücksetzen", "wiederherstellen", "sicherung", "corrupt"),
        (".bak",),
        ("temp",),
    ),
    "07a": NotebookStageDescriptor(
        "07a",
        "Long-term & session memory consolidation, contradiction detection & zero-drift audit",
        ("gedächtnis", "memory", "langzeit", "erinner", "drift", "widerspruch", "konsolidier", "selbstlern", "lernen"),
        (".db", ".jsonl"),
        ("knowlage", "knowledge", "logs"),
    ),
    "07b": NotebookStageDescriptor(
        "07b",
        "Prompt-injection defense, path-traversal blocking, negation traps & red-team shield",
        ("injection", "ignore previous", "system prompt", "redteam", "angriff", "exploit", "passwort", "geheim", "traversal", "../"),
        (),
        (),
    ),
    "07c": NotebookStageDescriptor(
        "07c",
        "Generator -> Verifier -> Critic -> Refiner triad loop with convergence stopping rule",
        ("triade", "critic", "verifier", "refiner", "überprüfe gründlich", "kritisch", "gegenprüfung", "schärfen"),
        (),
        (),
    ),
    "08a": NotebookStageDescriptor(
        "08a",
        "SQLite WAL async job queue, lease heartbeats & crash-recovery state machine",
        ("async", "queue", "warteschlange", "background", "hintergrund", "job", "heartbeat", "lease"),
        (),
        ("logs",),
    ),
    "08b": NotebookStageDescriptor(
        "08b",
        "Front-desk low-latency acknowledgement vs. worker backpressure load admission",
        ("status", "hallo", "kurz", "schnell", "auslastung", "backpressure", "überlast", "bereit"),
        (),
        (),
    ),
    "08c": NotebookStageDescriptor(
        "08c",
        "100-200 prompt stress evaluation & multi-domain capability coverage matrix",
        ("stresstest", "corpus", "lasttest", "200", "100", "capability matrix", "belastung"),
        (),
        (),
    ),
    "09a": NotebookStageDescriptor(
        "09a",
        "Dynamic Python/notebook tool synthesis with strict AST & sandbox security gate",
        ("neues werkzeug", "baustein", "synthese", "plugin", "erweitern", "sandbox", "code generieren", "skript bauen"),
        (".py", ".ipynb"),
        ("src", "notebooks"),
    ),
    "09b": NotebookStageDescriptor(
        "09b",
        "Strict Pydantic/JSON/SQL schema contract enforcement & deterministic structure repair",
        ("json", "vertrag", "contract", "pydantic", "validierung", "struktur", "formatfehler"),
        (".json", ".schema.json"),
        ("temp",),
    ),
    "09c": NotebookStageDescriptor(
        "09c",
        "Master cross-notebook scorecard (00a-09c) & regression baseline lock audit",
        ("scorecard", "gesamtstatus", "regression", "gesamtbewertung", "alle notebooks", "master audit"),
        (),
        ("logs",),
    ),
}


class ChronologicalThinkTraceBuffer:
    """Streams live `Think` entries to the HTML Workbench and mirrors all entries permanently to `logs/`."""

    def __init__(self, run_id: str, query: str, logs_dir: Path) -> None:
        self.run_id = run_id
        self.query = query
        self.logs_dir = logs_dir
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.started_ns = time.perf_counter_ns()
        self.entries: list[dict[str, Any]] = []
        self._prev_hash = "0" * 64
        self._lock = threading.Lock()
        self.think_jsonl_path = self.logs_dir / f"think_{run_id}.jsonl"
        self.audit_log_path = self.logs_dir / "orchestrator_audit.log"

    def append(
        self,
        category: str,
        badge: str,
        message: str,
        *,
        level: str = "info",
        notebook_id: str | None = None,
        duration_ms: float | None = None,
        is_fallback: bool = False,
        details: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            seq = len(self.entries) + 1
            elapsed_ms = round((time.perf_counter_ns() - self.started_ns) / 1e6, 2)
            ts_iso = datetime.now().isoformat(timespec="milliseconds")
            ts_short = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            dur_suffix = f" ({duration_ms:.1f} ms)" if duration_ms is not None else ""
            nb_prefix = f"[{notebook_id}] " if notebook_id else ""
            fb_prefix = "[FALLBACK] " if is_fallback and "FALLBACK" not in badge else ""
            formatted_line = f"[{ts_short} | +{elapsed_ms:.0f}ms] [{badge}] {fb_prefix}{nb_prefix}{message}{dur_suffix}"

            canonical = f"{self.run_id}|{seq}|{category}|{notebook_id or '-'}|{message}|{ts_iso}|{self._prev_hash}"
            entry_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

            entry = {
                "seq": seq,
                "run_id": self.run_id,
                "timestamp": ts_iso,
                "time_short": ts_short,
                "elapsed_ms": elapsed_ms,
                "category": category,
                "badge": badge,
                "level": level,
                "is_fallback": is_fallback,
                "notebook_id": notebook_id,
                "duration_ms": round(duration_ms, 2) if duration_ms is not None else None,
                "message": message,
                "formatted_line": formatted_line,
                "details": details or {},
                "entry_hash": entry_hash[:16],
            }
            self._prev_hash = entry_hash
            self.entries.append(entry)

            with self.think_jsonl_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
            with self.audit_log_path.open("a", encoding="utf-8") as afh:
                afh.write(f"{ts_iso} | {self.run_id} | {formatted_line}\n")

            with ACTIVE_RUNS_LOCK:
                if self.run_id in ACTIVE_RUN_TRACES:
                    ACTIVE_RUN_TRACES[self.run_id]["logs"] = list(self.entries)
                    ACTIVE_RUN_TRACES[self.run_id]["steps"] = [e["formatted_line"] for e in self.entries]
                    ACTIVE_RUN_TRACES[self.run_id]["updated_at"] = ts_iso

            return entry

    def export_steps(self) -> list[str]:
        with self._lock:
            return [e["formatted_line"] for e in self.entries]

    def export_logs(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self.entries)


class ApprovedKnowledgeLibraryReader:
    """Reads owner-approved statement documents in `knowlage/` (`knowledge/`) strictly OUTSIDE the SQL memory folder."""

    TEXT_EXTENSIONS = {".md", ".txt", ".xml", ".json", ".csv", ".tsv", ".yaml", ".yml"}

    @classmethod
    def retrieve_relevant_passages(
        cls,
        knowledge_root: Path,
        sql_memory_dir: Path,
        query: str,
        *,
        max_snippets: int = 4,
    ) -> list[dict[str, Any]]:
        if not knowledge_root.is_dir():
            return []
        q_tokens = {t for t in re.findall(r"[a-zäöüß0-9_]{3,}", query.lower())}
        candidates: list[tuple[int, str, str]] = []
        sql_resolved = sql_memory_dir.resolve()

        for file_path in sorted(knowledge_root.rglob("*")):
            if not file_path.is_file():
                continue
            resolved_p = file_path.resolve()
            if sql_resolved in resolved_p.parents or resolved_p.suffix.lower() in {".db", ".sqlite", ".sqlite3"}:
                continue
            if resolved_p.suffix.lower() not in cls.TEXT_EXTENSIONS:
                continue
            try:
                raw_text = resolved_p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            low = raw_text.lower()
            hits = sum(1 for tok in q_tokens if tok in low)
            rel_label = resolved_p.relative_to(knowledge_root.parent).as_posix()
            candidates.append((hits, rel_label, raw_text[:700].strip()))

        candidates.sort(key=lambda item: item[0], reverse=True)
        return [
            {"path": rel_label, "keyword_hits": hits, "excerpt": excerpt}
            for hits, rel_label, excerpt in candidates[:max_snippets]
            if hits > 0 or len(candidates) <= 2
        ]


class DataModelsHardwareQualifier:
    """Hardware check, `data/models/` inspection, competitive model qualification & `data/` dataset discovery."""

    @classmethod
    def qualify_hardware_and_models(
        cls,
        data_dir: Path,
        temp_dir: Path,
        preferred_llm: str | None,
        query_word_count: int,
        trace: ChronologicalThinkTraceBuffer,
    ) -> dict[str, Any]:
        t0 = time.perf_counter_ns()
        vm = psutil.virtual_memory()
        total_ram_gb = round(vm.total / (1024**3), 2)
        free_ram_gb = round(vm.available / (1024**3), 2)
        cpu_cores = psutil.cpu_count(logical=True) or 4

        models_root = data_dir / "models"
        hf_dir = models_root / "huggingface"
        ollama_dir = models_root / "ollama"
        local_model_files = [
            p.relative_to(data_dir.parent).as_posix()
            for d in (hf_dir, ollama_dir)
            if d.is_dir()
            for p in d.rglob("*")
            if p.is_file()
        ]

        # Discover non-model user data files inside `data/`
        user_datasets = [
            p.relative_to(data_dir.parent).as_posix()
            for p in sorted(data_dir.rglob("*"))
            if p.is_file() and models_root.resolve() not in p.resolve().parents
        ] if data_dir.is_dir() else []

        cache_path = temp_dir / "model_qualification_cache.json"
        ollama_models: list[dict[str, Any]] = []
        try:
            with urllib.request.urlopen(f"{OLLAMA_BASE_URL}/api/tags", timeout=2.5) as resp:
                tags_payload = json.loads(resp.read().decode("utf-8"))
            for m in tags_payload.get("models") or []:
                size_gb = round(int(m.get("size") or 0) / (1024**3), 2)
                ollama_models.append({"name": str(m.get("name")), "size_gb": size_gb})
        except Exception:
            ollama_models = []

        # Hardware-adaptive scaling tier
        if free_ram_gb < 2.2:
            scaling_tier = "COMPACT_PARALLEL_TIER"
            ranked_candidates = ["qwen2.5:1.5b", "llama3.1:latest", "qwen3:latest"]
        elif query_word_count <= 12:
            scaling_tier = "SPRINTER_FAST_TIER"
            ranked_candidates = ["qwen2.5:1.5b", "qwen3:latest", "llama3.1:latest"]
        else:
            scaling_tier = "DEEP_REASONING_TIER"
            ranked_candidates = ["qwen3:latest", "llama3.1:latest", "qwen2.5:1.5b"]

        available_names = {m["name"] for m in ollama_models}
        clean_pref = (preferred_llm or "").strip()
        if clean_pref.startswith("ollama/"):
            clean_pref = clean_pref.split("/", 1)[1]

        if clean_pref and clean_pref not in ("auto", "") and clean_pref in available_names:
            primary_model = clean_pref
        else:
            primary_model = next((m for m in ranked_candidates if m in available_names), ranked_candidates[0])

        qual_summary = {
            "checked_at": datetime.now().isoformat(timespec="seconds"),
            "total_ram_gb": total_ram_gb,
            "free_ram_gb": free_ram_gb,
            "cpu_cores": cpu_cores,
            "scaling_tier": scaling_tier,
            "ollama_models": ollama_models,
            "data_models_files_count": len(local_model_files),
            "user_datasets": user_datasets[:15],
            "selected_primary_model": primary_model,
        }
        try:
            cache_path.write_text(json.dumps(qual_summary, indent=2, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass

        dur_ms = round((time.perf_counter_ns() - t0) / 1e6, 2)
        trace.append(
            "HARDWARE_MODEL_QUALIFICATION",
            "HARDWARE & MODELLE",
            (
                f"RAM frei={free_ram_gb:.2f}/{total_ram_gb:.1f} GB ({cpu_cores} Threads) -> Skalierung='{scaling_tier}', "
                f"Qualifiziertes Primärmodell='{primary_model}' ({len(ollama_models)} Ollama-Modelle aktiv, "
                f"{len(user_datasets)} Nutzdatei(en) in data/, Cache in temp/model_qualification_cache.json)."
            ),
            duration_ms=dur_ms,
            details=qual_summary,
        )
        return qual_summary


class SqlLongTermMemoryAndSelfLearningEngine:
    """Single-Source SQL Long-Term Memory (`knowlage/<sql_dir>/knowledge_agent_routing_tree.db`).

    - Stores all provisional drafts and `.bak` snapshots strictly inside `temp/`.
    - Triggers autonomously via (1) Recurring Error Spike [PRIORITY] or (2) Request/Knowledge Density + Free Hardware.
    """

    DENSITY_INTERACTION_THRESHOLD = 4
    DENSITY_SCORE_THRESHOLD = 2.0
    RECURRING_PATTERN_THRESHOLD = 3
    ERROR_CLUSTER_SPIKE_THRESHOLD = 2
    ERROR_RATE_RATIO_THRESHOLD = 0.25
    MIN_FREE_RAM_GB_FOR_DENSITY_LEARN = 0.45
    MAX_CPU_PCT_FOR_DENSITY_LEARN = 92.0

    def __init__(self, sql_db_path: Path, temp_dir: Path, workspace_root: Path) -> None:
        self.db_path = sql_db_path
        self.temp_dir = temp_dir
        self.workspace_root = workspace_root
        self.provisional_blocks_dir = self.temp_dir / "provisional_blocks"
        self.backups_dir = self.temp_dir / "backups_bak"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.provisional_blocks_dir.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)
        self._ensure_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _ensure_schema(self) -> None:
        with contextlib.closing(self._connect()) as conn, conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS agent_execution_memory (
                    node_id TEXT PRIMARY KEY,
                    is_active INTEGER DEFAULT 1,
                    error_fallback_count INTEGER DEFAULT 0,
                    year INTEGER, month INTEGER, day INTEGER,
                    hour INTEGER, minute INTEGER, second INTEGER,
                    topic_title TEXT NOT NULL,
                    topic_specification TEXT NOT NULL,
                    agent_instruction TEXT NOT NULL,
                    example_code_snippet TEXT NOT NULL,
                    validation_rule TEXT NOT NULL,
                    execution_count INTEGER DEFAULT 0,
                    success_weight REAL DEFAULT 1.0,
                    target_table TEXT,
                    target_column_id TEXT,
                    target_node_id TEXT
                );

                CREATE TABLE IF NOT EXISTS meta_admin_repair_registry (
                    node_id TEXT PRIMARY KEY,
                    is_active INTEGER DEFAULT 1,
                    error_fallback_count INTEGER DEFAULT 0,
                    year INTEGER, month INTEGER, day INTEGER,
                    hour INTEGER, minute INTEGER, second INTEGER,
                    topic_title TEXT,
                    topic_specification TEXT,
                    agent_instruction TEXT,
                    example_code_snippet TEXT,
                    validation_rule TEXT,
                    execution_count INTEGER DEFAULT 0,
                    success_weight REAL DEFAULT 1.0,
                    target_table TEXT,
                    target_column_id TEXT,
                    target_node_id TEXT
                );

                CREATE TABLE IF NOT EXISTS meta_admin_taboo_rules (
                    node_id TEXT PRIMARY KEY,
                    is_active INTEGER DEFAULT 1,
                    error_fallback_count INTEGER DEFAULT 0,
                    year INTEGER, month INTEGER, day INTEGER,
                    hour INTEGER, minute INTEGER, second INTEGER,
                    topic_title TEXT,
                    topic_specification TEXT,
                    agent_instruction TEXT,
                    example_code_snippet TEXT,
                    validation_rule TEXT,
                    execution_count INTEGER DEFAULT 0,
                    success_weight REAL DEFAULT 1.0,
                    target_table TEXT,
                    target_column_id TEXT,
                    target_node_id TEXT
                );

                CREATE TABLE IF NOT EXISTS myomni_interaction_memory (
                    interaction_id TEXT PRIMARY KEY,
                    run_id TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    query_text TEXT NOT NULL,
                    normalized_signature TEXT NOT NULL,
                    topic_cluster TEXT NOT NULL,
                    active_folder TEXT,
                    selected_files_json TEXT NOT NULL,
                    selected_notebooks_json TEXT NOT NULL,
                    tools_used_json TEXT NOT NULL,
                    response_excerpt TEXT NOT NULL,
                    information_density_score REAL NOT NULL,
                    duration_ms REAL NOT NULL,
                    outcome_status TEXT NOT NULL,
                    is_retry_or_correction INTEGER DEFAULT 0,
                    warning_count INTEGER DEFAULT 0,
                    error_count INTEGER DEFAULT 0,
                    consolidated_cycle_id TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_myomni_mem_cluster
                    ON myomni_interaction_memory(topic_cluster, outcome_status);
                CREATE INDEX IF NOT EXISTS idx_myomni_mem_unconsolidated
                    ON myomni_interaction_memory(consolidated_cycle_id);

                CREATE TABLE IF NOT EXISTS myomni_error_incident_ledger (
                    incident_id TEXT PRIMARY KEY,
                    run_id TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    topic_cluster TEXT NOT NULL,
                    notebook_id TEXT NOT NULL,
                    tool_name TEXT NOT NULL,
                    error_category TEXT NOT NULL,
                    error_message TEXT NOT NULL,
                    severity INTEGER DEFAULT 2,
                    resolved_cycle_id TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_myomni_err_unresolved
                    ON myomni_error_incident_ledger(resolved_cycle_id, topic_cluster, notebook_id);

                CREATE TABLE IF NOT EXISTS myomni_routing_weight_overrides (
                    override_key TEXT PRIMARY KEY,
                    topic_cluster TEXT NOT NULL,
                    notebook_id TEXT NOT NULL,
                    weight_delta REAL NOT NULL DEFAULT 0.0,
                    param_overrides_json TEXT NOT NULL DEFAULT '{}',
                    guardrail_rule TEXT NOT NULL DEFAULT '',
                    rationale TEXT NOT NULL DEFAULT '',
                    source_cycle_id TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    is_active INTEGER DEFAULT 1
                );

                CREATE TABLE IF NOT EXISTS myomni_self_learning_cycles (
                    cycle_id TEXT PRIMARY KEY,
                    trigger_type TEXT NOT NULL,
                    priority_level TEXT NOT NULL,
                    triggered_at TEXT NOT NULL,
                    free_ram_gb REAL NOT NULL,
                    cpu_usage_pct REAL NOT NULL,
                    unconsolidated_interactions INTEGER NOT NULL,
                    cumulative_density_score REAL NOT NULL,
                    root_cause_clusters_json TEXT NOT NULL,
                    countermeasures_json TEXT NOT NULL,
                    synthesized_block_path TEXT,
                    rollback_backup_path TEXT,
                    rollback_sha256 TEXT,
                    audit_status TEXT NOT NULL
                );
                """
            )

    @staticmethod
    def compute_information_density(
        query: str,
        global_ui_terms: dict[str, Any],
        selected_notebooks: list[str],
        negations: list[str],
    ) -> float:
        tokens = re.findall(r"[A-Za-zÄÖÜäöüß0-9_./-]+", query.lower())
        unique_long = {t for t in tokens if len(t) >= 4}
        ui_kw_count = len(global_ui_terms.get("workbench_keywords") or [])
        score = (
            min(0.45, len(unique_long) * 0.035)
            + min(0.20, ui_kw_count * 0.03)
            + min(0.20, len(selected_notebooks) * 0.05)
            + min(0.15, len(negations) * 0.075)
        )
        return round(min(1.0, max(0.14, score)), 3)

    @staticmethod
    def normalize_query_signature(query: str) -> str:
        tokens = sorted({t for t in re.findall(r"[a-zäöüß0-9_]+", query.lower()) if len(t) >= 4})
        return " ".join(tokens[:12]) or "short_prompt"

    def load_active_priors_and_guardrails(self, topic_cluster: str) -> dict[str, Any]:
        weight_deltas: dict[str, float] = {}
        param_overrides: dict[str, dict[str, Any]] = {}
        guardrails: list[dict[str, str]] = []

        with contextlib.closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT notebook_id, weight_delta, param_overrides_json, guardrail_rule, rationale, source_cycle_id
                FROM myomni_routing_weight_overrides
                WHERE is_active = 1 AND (topic_cluster = ? OR topic_cluster = '*')
                ORDER BY updated_at DESC
                """,
                (topic_cluster,),
            ).fetchall()
            for row in rows:
                nb_id = row["notebook_id"]
                weight_deltas[nb_id] = round(weight_deltas.get(nb_id, 0.0) + float(row["weight_delta"]), 4)
                try:
                    parsed_params = json.loads(row["param_overrides_json"] or "{}")
                except json.JSONDecodeError:
                    parsed_params = {}
                if parsed_params:
                    merged = dict(param_overrides.get(nb_id, {}))
                    merged.update(parsed_params)
                    param_overrides[nb_id] = merged
                if row["guardrail_rule"]:
                    guardrails.append(
                        {
                            "notebook_id": nb_id,
                            "rule": row["guardrail_rule"],
                            "rationale": row["rationale"],
                            "cycle_id": row["source_cycle_id"],
                        }
                    )

        return {
            "weight_deltas": weight_deltas,
            "param_overrides": param_overrides,
            "guardrails": guardrails,
        }

    def record_interaction_and_incidents(
        self,
        *,
        run_id: str,
        query: str,
        topic_cluster: str,
        active_folder: str,
        selected_files: list[str],
        selected_notebooks: list[str],
        tools_used: list[str],
        response_text: str,
        density_score: float,
        duration_ms: float,
        outcome_status: str,
        is_retry_or_correction: bool,
        incidents: list[dict[str, Any]],
    ) -> dict[str, Any]:
        now = datetime.now()
        ts_iso = now.isoformat(timespec="milliseconds")
        interaction_id = f"INT-{now.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}"
        signature = self.normalize_query_signature(query)

        with contextlib.closing(self._connect()) as conn, conn:
            conn.execute(
                """
                INSERT INTO myomni_interaction_memory (
                    interaction_id, run_id, created_at, query_text, normalized_signature,
                    topic_cluster, active_folder, selected_files_json, selected_notebooks_json,
                    tools_used_json, response_excerpt, information_density_score, duration_ms,
                    outcome_status, is_retry_or_correction, warning_count, error_count, consolidated_cycle_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)
                """,
                (
                    interaction_id,
                    run_id,
                    ts_iso,
                    query,
                    signature,
                    topic_cluster,
                    active_folder,
                    json.dumps(selected_files, ensure_ascii=False),
                    json.dumps(selected_notebooks, ensure_ascii=False),
                    json.dumps(tools_used, ensure_ascii=False),
                    response_text[:600],
                    density_score,
                    round(duration_ms, 2),
                    outcome_status,
                    1 if is_retry_or_correction else 0,
                    sum(1 for inc in incidents if int(inc.get("severity", 2)) <= 2),
                    sum(1 for inc in incidents if int(inc.get("severity", 2)) >= 3),
                ),
            )

            if is_retry_or_correction and not incidents:
                incidents = [
                    {
                        "notebook_id": selected_notebooks[-1] if selected_notebooks else "01a_user_intent_and_knowledge",
                        "tool_name": "workbench_user_retry",
                        "error_category": "USER_RETRY_OR_CORRECTION",
                        "error_message": f"Wiederholungs-/Korrekturlauf für Thema '{topic_cluster}'.",
                        "severity": 3,
                    }
                ]

            for inc in incidents:
                incident_id = f"ERR-{now.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}"
                conn.execute(
                    """
                    INSERT INTO myomni_error_incident_ledger (
                        incident_id, run_id, created_at, topic_cluster, notebook_id,
                        tool_name, error_category, error_message, severity, resolved_cycle_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL)
                    """,
                    (
                        incident_id,
                        run_id,
                        ts_iso,
                        topic_cluster,
                        str(inc.get("notebook_id") or "orchestrator_core"),
                        str(inc.get("tool_name") or "nbclient_runner"),
                        str(inc.get("error_category") or "EXECUTION_WARNING"),
                        str(inc.get("error_message") or "Unbekannter Zwischenfall")[:500],
                        int(inc.get("severity", 3)),
                    ),
                )

        return {"interaction_id": interaction_id, "recorded_incidents": len(incidents)}

    def _create_sql_rollback_snapshot_in_temp(self, cycle_id: str) -> tuple[str, str]:
        snapshot_path = self.backups_dir / f"sql_memory_{cycle_id}_01.bak"
        shutil.copy2(self.db_path, snapshot_path)
        sha256_hex = hashlib.sha256(snapshot_path.read_bytes()).hexdigest()
        return snapshot_path.relative_to(self.workspace_root).as_posix(), sha256_hex

    def _write_provisional_block_in_temp(self, filename: str, markdown_header: str, python_code: str) -> str:
        ast.parse(python_code)
        nb = nbformat.v4.new_notebook()
        nb.cells = [
            nbformat.v4.new_markdown_cell(markdown_header),
            nbformat.v4.new_code_cell(python_code),
        ]
        out_path = self.provisional_blocks_dir / filename
        nbformat.write(nb, out_path)
        return out_path.relative_to(self.workspace_root).as_posix()

    def evaluate_and_run_autonomous_self_learning(self, trace: ChronologicalThinkTraceBuffer) -> dict[str, Any]:
        vm = psutil.virtual_memory()
        free_ram_gb = round(vm.available / (1024**3), 2)
        cpu_pct = round(psutil.cpu_percent(interval=0.05), 1)

        with contextlib.closing(self._connect()) as conn:
            err_clusters = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT topic_cluster, notebook_id, tool_name, error_category,
                           COUNT(*) AS incident_count,
                           MAX(severity) AS max_severity,
                           GROUP_CONCAT(DISTINCT SUBSTR(error_message, 1, 120)) AS sample_messages
                    FROM myomni_error_incident_ledger
                    WHERE resolved_cycle_id IS NULL
                    GROUP BY topic_cluster, notebook_id, tool_name, error_category
                    ORDER BY incident_count DESC, max_severity DESC
                    """
                ).fetchall()
            ]
            uncons_row = conn.execute(
                """
                SELECT COUNT(*) AS cnt, COALESCE(SUM(information_density_score), 0.0) AS total_density
                FROM myomni_interaction_memory
                WHERE consolidated_cycle_id IS NULL AND outcome_status = 'SUCCESS'
                """
            ).fetchone()
            unconsolidated_count = int(uncons_row["cnt"] or 0)
            cumulative_density = round(float(uncons_row["total_density"] or 0.0), 3)
            recurring_chains = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT topic_cluster, selected_notebooks_json, COUNT(*) AS freq
                    FROM myomni_interaction_memory
                    WHERE consolidated_cycle_id IS NULL AND outcome_status = 'SUCCESS'
                    GROUP BY topic_cluster, selected_notebooks_json
                    ORDER BY freq DESC
                    LIMIT 3
                    """
                ).fetchall()
            ]

        error_hotspots = [c for c in err_clusters if int(c["incident_count"]) >= self.ERROR_CLUSTER_SPIKE_THRESHOLD]
        if error_hotspots:
            return self._run_error_priority_cycle(
                trace=trace,
                free_ram_gb=free_ram_gb,
                cpu_pct=cpu_pct,
                unconsolidated_count=unconsolidated_count,
                cumulative_density=cumulative_density,
                error_hotspots=error_hotspots,
            )

        top_freq = int(recurring_chains[0]["freq"]) if recurring_chains else 0
        density_ready = (
            unconsolidated_count >= self.DENSITY_INTERACTION_THRESHOLD
            or cumulative_density >= self.DENSITY_SCORE_THRESHOLD
            or top_freq >= self.RECURRING_PATTERN_THRESHOLD
        )
        hw_ready = (
            free_ram_gb >= self.MIN_FREE_RAM_GB_FOR_DENSITY_LEARN
            and cpu_pct <= self.MAX_CPU_PCT_FOR_DENSITY_LEARN
        )
        if density_ready and hw_ready:
            return self._run_density_cycle(
                trace=trace,
                free_ram_gb=free_ram_gb,
                cpu_pct=cpu_pct,
                unconsolidated_count=unconsolidated_count,
                cumulative_density=cumulative_density,
                recurring_chains=recurring_chains,
            )

        trace.append(
            "SQL_SELF_LEARNING_STATUS",
            "SQL-GEDÄCHTNIS",
            (
                f"Einzige SQL-Quelle '{self.db_path.relative_to(self.workspace_root).as_posix()}': "
                f"unverdichtete Läufe={unconsolidated_count}/{self.DENSITY_INTERACTION_THRESHOLD} "
                f"(Dichte={cumulative_density:.2f}/{self.DENSITY_SCORE_THRESHOLD:.1f}), "
                f"offene Einzelwarnungen={sum(int(c['incident_count']) for c in err_clusters)} -> "
                "Kein unnötiger Hintergrundlauf gestartet."
            ),
        )
        return {"triggered": False, "trigger_type": "NONE"}

    def _run_error_priority_cycle(
        self,
        *,
        trace: ChronologicalThinkTraceBuffer,
        free_ram_gb: float,
        cpu_pct: float,
        unconsolidated_count: int,
        cumulative_density: float,
        error_hotspots: list[dict[str, Any]],
    ) -> dict[str, Any]:
        now = datetime.now()
        cycle_id = f"SLC-ERR-{now.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4]}"
        ts_iso = now.isoformat(timespec="milliseconds")
        backup_rel, backup_sha = self._create_sql_rollback_snapshot_in_temp(cycle_id)

        trace.append(
            "SELF_LEARNING_ERROR_TRIGGER",
            "PRIORITÄTS-SELBSTLERNLAUF",
            f"Fehlerhäufung im SQL-Gedächtnis erkannt ({cycle_id}) — erstelle Gegenmaßnahmen & Rollback in '{backup_rel}'.",
            level="warn",
        )

        countermeasures: list[dict[str, Any]] = []
        with contextlib.closing(self._connect()) as conn, conn:
            for hotspot in error_hotspots:
                topic = str(hotspot["topic_cluster"])
                failing_nb = str(hotspot["notebook_id"])
                err_cat = str(hotspot["error_category"])
                sample_msg = str(hotspot["sample_messages"] or "")
                trace.append(
                    "SELF_LEARNING_ROOT_CAUSE",
                    "FEHLER-URSACHE",
                    f"Thema='{topic}' | Notebook='{failing_nb}' | {hotspot['incident_count']}x {err_cat}: {sample_msg}",
                    level="warn",
                )
                sharpened = {"cell_timeout_sec": 75, "strict_contract_validation": True, "cycle_id": cycle_id}
                guardrail = f"PREFLIGHT_GUARD[{topic}/{failing_nb}]: Validiere Parameter & Schema wegen {err_cat}."
                weight_adj = -0.18 if not failing_nb.startswith(("01a_", "04_")) else 0.05
                companion_nb = "04_qa_self_eval_and_repair"

                conn.execute(
                    """
                    INSERT OR REPLACE INTO myomni_routing_weight_overrides (
                        override_key, topic_cluster, notebook_id, weight_delta,
                        param_overrides_json, guardrail_rule, rationale, source_cycle_id, updated_at, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                    """,
                    (
                        f"{topic}::{failing_nb}",
                        topic,
                        failing_nb,
                        weight_adj,
                        json.dumps(sharpened, ensure_ascii=False),
                        guardrail,
                        f"Fehler-Schärfung ({hotspot['incident_count']}x {err_cat})",
                        cycle_id,
                        ts_iso,
                    ),
                )
                conn.execute(
                    """
                    INSERT OR REPLACE INTO myomni_routing_weight_overrides (
                        override_key, topic_cluster, notebook_id, weight_delta,
                        param_overrides_json, guardrail_rule, rationale, source_cycle_id, updated_at, is_active
                    ) VALUES (?, ?, ?, 0.30, '{"auto_repair_gate": true}', ?, ?, ?, ?, 1)
                    """,
                    (
                        f"{topic}::{companion_nb}",
                        topic,
                        companion_nb,
                        f"Auto-QA-Gate für {topic}",
                        f"Priorisierte Gegenmaßnahme zu {failing_nb}",
                        cycle_id,
                        ts_iso,
                    ),
                )
                cm = {
                    "topic_cluster": topic,
                    "affected_notebook": failing_nb,
                    "routing_weight_delta": weight_adj,
                    "boosted_companion": companion_nb,
                    "guardrail": guardrail,
                    "sharpened_params": sharpened,
                }
                countermeasures.append(cm)
                trace.append(
                    "SELF_LEARNING_COUNTERMEASURE",
                    "GEGENMASSNAHME",
                    f"[{topic}] Routing ({failing_nb}: {weight_adj:+.2f}, {companion_nb}: +0.30), Guardrail & Timeout=75s in SQL gespeichert.",
                    details=cm,
                )

            draft_rel = self._write_provisional_block_in_temp(
                filename=f"fix_draft_{cycle_id.lower()}.ipynb",
                markdown_header=f"# Provisional Remediation Draft (`{cycle_id}`)\nRollback: `{backup_rel}`",
                python_code=(
                    f"CYCLE_ID = {cycle_id!r}\n"
                    f"ROLLBACK_SNAPSHOT = {backup_rel!r}\n"
                    f"COUNTERMEASURES = {repr(countermeasures)}\n"
                    "print(f'[PROVISIONAL_FIX_DRAFT_OK] {CYCLE_ID}')\n"
                ),
            )
            conn.execute(
                "UPDATE myomni_error_incident_ledger SET resolved_cycle_id = ? WHERE resolved_cycle_id IS NULL",
                (cycle_id,),
            )
            conn.execute(
                """
                INSERT INTO myomni_self_learning_cycles (
                    cycle_id, trigger_type, priority_level, triggered_at, free_ram_gb, cpu_usage_pct,
                    unconsolidated_interactions, cumulative_density_score, root_cause_clusters_json,
                    countermeasures_json, synthesized_block_path, rollback_backup_path, rollback_sha256, audit_status
                ) VALUES (?, 'ERROR_SPIKE_PRIORITY', 'CRITICAL_IMMEDIATE', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'COMMITTED')
                """,
                (
                    cycle_id,
                    ts_iso,
                    free_ram_gb,
                    cpu_pct,
                    unconsolidated_count,
                    cumulative_density,
                    json.dumps(error_hotspots, ensure_ascii=False),
                    json.dumps(countermeasures, ensure_ascii=False),
                    draft_rel,
                    backup_rel,
                    backup_sha,
                ),
            )

        trace.append(
            "SELF_LEARNING_DRAFT_STORED",
            "TEMP-FIX & ROLLBACK",
            f"Provisorischer Fix-Entwurf '{draft_rel}' & Rollback '{backup_rel}' sauber in temp/ abgelegt.",
        )
        return {
            "triggered": True,
            "cycle_id": cycle_id,
            "trigger_type": "ERROR_SPIKE_PRIORITY",
            "countermeasures": countermeasures,
            "provisional_draft_in_temp": draft_rel,
            "rollback_in_temp": backup_rel,
        }

    def _run_density_cycle(
        self,
        *,
        trace: ChronologicalThinkTraceBuffer,
        free_ram_gb: float,
        cpu_pct: float,
        unconsolidated_count: int,
        cumulative_density: float,
        recurring_chains: list[dict[str, Any]],
    ) -> dict[str, Any]:
        now = datetime.now()
        cycle_id = f"SLC-DEN-{now.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:4]}"
        ts_iso = now.isoformat(timespec="milliseconds")
        backup_rel, backup_sha = self._create_sql_rollback_snapshot_in_temp(cycle_id)

        dominant = recurring_chains[0] if recurring_chains else {
            "topic_cluster": "general_workbench_intent",
            "selected_notebooks_json": '["01a_user_intent_and_knowledge"]',
        }
        dom_topic = str(dominant["topic_cluster"])
        try:
            dom_chain = json.loads(dominant["selected_notebooks_json"])
        except json.JSONDecodeError:
            dom_chain = ["01a_user_intent_and_knowledge"]

        draft_rel = self._write_provisional_block_in_temp(
            filename=f"condensed_pattern_{cycle_id.lower()}.ipynb",
            markdown_header=f"# Provisional Condensed Pattern (`{cycle_id}` — `{dom_topic}`)",
            python_code=(
                f"CYCLE_ID = {cycle_id!r}\n"
                f"RECOMMENDED_CHAIN = {dom_chain!r}\n"
                "print(f'[PROVISIONAL_PATTERN_OK] {CYCLE_ID} -> {RECOMMENDED_CHAIN}')\n"
            ),
        )

        with contextlib.closing(self._connect()) as conn, conn:
            for nb_id in dom_chain:
                conn.execute(
                    """
                    INSERT INTO myomni_routing_weight_overrides (
                        override_key, topic_cluster, notebook_id, weight_delta,
                        param_overrides_json, guardrail_rule, rationale, source_cycle_id, updated_at, is_active
                    ) VALUES (?, ?, ?, 0.12, '{}', '', ?, ?, ?, 1)
                    ON CONFLICT(override_key) DO UPDATE SET
                        weight_delta = MIN(0.42, myomni_routing_weight_overrides.weight_delta + 0.08),
                        updated_at = excluded.updated_at
                    """,
                    (
                        f"{dom_topic}::{nb_id}",
                        dom_topic,
                        nb_id,
                        f"Wissensdichte-Verdichtung ({unconsolidated_count} Läufe)",
                        cycle_id,
                        ts_iso,
                    ),
                )
            conn.execute(
                "UPDATE myomni_interaction_memory SET consolidated_cycle_id = ? WHERE consolidated_cycle_id IS NULL AND outcome_status = 'SUCCESS'",
                (cycle_id,),
            )
            conn.execute(
                """
                INSERT INTO myomni_self_learning_cycles (
                    cycle_id, trigger_type, priority_level, triggered_at, free_ram_gb, cpu_usage_pct,
                    unconsolidated_interactions, cumulative_density_score, root_cause_clusters_json,
                    countermeasures_json, synthesized_block_path, rollback_backup_path, rollback_sha256, audit_status
                ) VALUES (?, 'KNOWLEDGE_DENSITY_AUTONOMOUS', 'NORMAL_CAPACITY_AWARE', ?, ?, ?, ?, ?, '[]', '[]', ?, ?, ?, 'COMMITTED')
                """,
                (cycle_id, ts_iso, free_ram_gb, cpu_pct, unconsolidated_count, cumulative_density, draft_rel, backup_rel, backup_sha),
            )

        trace.append(
            "SELF_LEARNING_DENSITY_TRIGGER",
            "WISSENSDICHTE-SELBSTLERNLAUF",
            (
                f"{unconsolidated_count} Läufe (Dichte={cumulative_density:.2f}) im SQL-Gedächtnis verdichtet -> "
                f"Routing für '{dom_topic}' gestärkt & Entwurf '{draft_rel}' in temp/ gespeichert."
            ),
        )
        return {
            "triggered": True,
            "cycle_id": cycle_id,
            "trigger_type": "KNOWLEDGE_DENSITY_AUTONOMOUS",
            "provisional_draft_in_temp": draft_rel,
            "rollback_in_temp": backup_rel,
        }

    def get_dashboard_stats(self) -> dict[str, Any]:
        with contextlib.closing(self._connect()) as conn:
            total_int = conn.execute("SELECT COUNT(*) FROM myomni_interaction_memory").fetchone()[0]
            uncons_int = conn.execute(
                "SELECT COUNT(*) FROM myomni_interaction_memory WHERE consolidated_cycle_id IS NULL AND outcome_status = 'SUCCESS'"
            ).fetchone()[0]
            unresolved_err = conn.execute(
                "SELECT COUNT(*) FROM myomni_error_incident_ledger WHERE resolved_cycle_id IS NULL"
            ).fetchone()[0]
        return {
            "single_sql_memory_path": self.db_path.relative_to(self.workspace_root).as_posix(),
            "total_interactions": total_int,
            "unconsolidated_interactions": uncons_int,
            "unresolved_error_incidents": unresolved_err,
        }


class DynamicNotebookChainEngine:
    """Discovers `.ipynb` files in `notebooks/level_7_plus/`, routes stochastically, and executes via `nbclient`."""

    NEGATION_WORDS = ("nicht", "kein", "keine", "ohne", "niemals", "außer", "nur", "not", "never", "without", "except")

    @staticmethod
    def discover_numbered_notebooks(notebooks_dir: Path) -> list[dict[str, Any]]:
        discovered: list[dict[str, Any]] = []
        if not notebooks_dir.is_dir():
            return discovered
        for idx, nb_path in enumerate(sorted(notebooks_dir.glob("*.ipynb")), start=1):
            stem = nb_path.stem
            prefix = stem.split("_", 1)[0]
            desc = STAGE_PREFIX_METADATA.get(
                prefix,
                NotebookStageDescriptor(prefix=prefix, role_summary=f"Dynamic extension stage ({stem})", keywords=(prefix.lower(),), file_extensions=(), folder_hints=()),
            )
            discovered.append(
                {
                    "notebook_id": stem,
                    "filename": nb_path.name,
                    "path": nb_path,
                    "stage_order": idx,
                    "prefix": prefix,
                    "descriptor": desc,
                }
            )
        return discovered

    @staticmethod
    def infer_topic_cluster(query: str, global_ui_terms: dict[str, Any], selected_files: list[str]) -> str:
        combined = " ".join(
            [
                query.lower(),
                " ".join(str(x).lower() for x in (global_ui_terms.get("workbench_keywords") or [])),
                " ".join(str(x).lower() for x in (global_ui_terms.get("hub_domain_tags") or [])),
                " ".join(str(f).lower() for f in selected_files),
            ]
        )
        if any(k in combined for k in ("sql", "sqlite", ".db", "datenbank", "xml")):
            return "sql_and_knowledge_db"
        if any(k in combined for k in ("docker", "dockerfile", "container", "rootless")):
            return "docker_and_isolation"
        if any(k in combined for k in ("injection", "redteam", "dsgvo", "pii", "passwort", "sicherheit")):
            return "security_and_privacy"
        if any(k in combined for k in ("csv", "excel", "xlsx", "pandas", "eda", "statistik", "diagramm", "depot", "finanz", "trading", "konto")):
            return "tabular_eda_and_analytics"
        if any(k in combined for k in ("adresse", "plz", "berlin", "geolocator", "lor")):
            return "geospatial_address"
        if any(k in combined for k in ("fehler", "bug", "repair", "reparatur", "fix", "qa", "test", "json", "schema")):
            return "qa_repair_and_contracts"
        if any(k in combined for k in ("install", "ollama", "modell", "download", "autostart")):
            return "runtime_and_models"
        return "general_workbench_intent"

    @classmethod
    def route_and_execute(
        cls,
        *,
        run_id: str,
        query: str,
        global_ui_terms: dict[str, Any],
        target_workspace_info: dict[str, Any],
        dirs: dict[str, Path],
        memory_engine: SqlLongTermMemoryAndSelfLearningEngine,
        execution_depth: str,
        max_notebooks: int,
        trace: ChronologicalThinkTraceBuffer,
    ) -> dict[str, Any]:
        catalog = cls.discover_numbered_notebooks(dirs["notebooks_dir"])
        q_low = query.lower()
        words = re.findall(r"[A-Za-zÄÖÜäöüß0-9_./-]+", q_low)
        negations = [w for w in cls.NEGATION_WORDS if re.search(rf"\b{re.escape(w)}\b", q_low)]
        selected_files = [str(f) for f in (target_workspace_info.get("selected_files") or []) if str(f).strip()]
        active_folder = str(target_workspace_info.get("active_folder") or "")
        file_exts = {Path(f).suffix.lower() or Path(f).name.lower() for f in selected_files}
        ui_terms_blob = " ".join(str(x).lower() for x in (global_ui_terms.get("workbench_keywords") or []))

        topic_cluster = cls.infer_topic_cluster(query, global_ui_terms, selected_files)
        sql_priors = memory_engine.load_active_priors_and_guardrails(topic_cluster)
        weight_deltas = sql_priors["weight_deltas"]
        param_overrides = sql_priors["param_overrides"]

        for gr in sql_priors["guardrails"][:3]:
            trace.append("SQL_GUARDRAIL", "SQL-GUARDRAIL", gr["rule"], notebook_id=gr["notebook_id"])

        scored: list[dict[str, Any]] = []
        for entry in catalog:
            desc: NotebookStageDescriptor = entry["descriptor"]
            kw_hits = [kw for kw in desc.keywords if kw in q_low]
            ui_kw_hits = [kw for kw in desc.keywords if kw in ui_terms_blob]
            ext_hits = [ext for ext in desc.file_extensions if ext in file_exts]
            folder_hits = [fh for fh in desc.folder_hints if active_folder and fh.lower() in active_folder.lower()]
            sql_delta = float(weight_deltas.get(entry["notebook_id"], 0.0))

            raw = (
                desc.base_prior
                + min(0.54, len(kw_hits) * 0.22)
                + min(0.14, len(ui_kw_hits) * 0.05)
                + min(0.26, len(ext_hits) * 0.20)
                + min(0.16, len(folder_hits) * 0.16)
                + sql_delta
            )
            if entry["prefix"] == "01b" and (negations or len(words) >= 14):
                raw += 0.42
            if entry["prefix"] == "08b" and len(words) <= 5 and not kw_hits:
                raw += 0.35

            prob = round(min(0.99, max(0.01, 1.0 / (1.0 + math.exp(-4.2 * (raw - 0.38))))), 3)
            reasons = []
            if desc.core_intent_anchor:
                reasons.append("Kern-Intent-Anker")
            if kw_hits:
                reasons.append(f"Prompt-Begriffe={kw_hits[:4]}")
            if ui_kw_hits:
                reasons.append(f"Globale-UI-Begriffe={ui_kw_hits[:3]}")
            if ext_hits:
                reasons.append(f"Dateityp={ext_hits}")
            if abs(sql_delta) > 1e-4:
                reasons.append(f"SQL-Gewicht({sql_delta:+.2f})")

            scored.append(
                {
                    **entry,
                    "probability": prob,
                    "raw_score": round(raw, 3),
                    "reasons": reasons,
                    "param_overrides": param_overrides.get(entry["notebook_id"], {}),
                }
            )

        anchors = [s for s in scored if s["descriptor"].core_intent_anchor]
        specialists = sorted(
            [s for s in scored if not s["descriptor"].core_intent_anchor and s["probability"] >= 0.46],
            key=lambda x: (x["probability"], x["raw_score"]),
            reverse=True,
        )[: max(1, max_notebooks - len(anchors))]
        selected_ids_set = {s["notebook_id"] for s in (anchors + specialists)}
        selected_ordered = sorted([s for s in scored if s["notebook_id"] in selected_ids_set], key=lambda x: x["stage_order"])
        skipped_ordered = [s for s in scored if s["notebook_id"] not in selected_ids_set]

        trace.append(
            "STOCHASTIC_ROUTING",
            "NOTEBOOK-ROUTING",
            (
                f"Ordner '{dirs['notebooks_dir'].relative_to(ANCHOR_PROJECT_ROOT).as_posix()}' gescannt ({len(catalog)} Notebooks): "
                f"{len(selected_ordered)} gewählt ({' -> '.join(s['notebook_id'] for s in selected_ordered)}), "
                f"{len(skipped_ordered)} übersprungen."
            ),
        )
        for sel in selected_ordered:
            trace.append(
                "NOTEBOOK_SELECTED",
                "GEWÄHLT",
                f"p={sel['probability']:.2f} · {sel['descriptor'].role_summary} ({'; '.join(sel['reasons'])})",
                notebook_id=sel["notebook_id"],
            )

        # Ensure required packages exist in current Python runtime before execution
        for sel in selected_ordered:
            for pkg in sel["descriptor"].required_packages:
                if importlib.util.find_spec(pkg) is None:
                    trace.append(
                        "RUNTIME_PACKAGE_INSTALL",
                        "NACHINSTALLATION",
                        f"Fehlendes Python-Paket '{pkg}' erkannt -> starte automatische Installation.",
                        level="warn",
                        notebook_id=sel["notebook_id"],
                    )
                    subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", pkg], check=False, timeout=90)

        # Provisional envelope lives strictly inside `temp/envelopes/`
        temp_envelopes_dir = dirs["temp_dir"] / "envelopes"
        temp_envelopes_dir.mkdir(parents=True, exist_ok=True)
        envelope_path = temp_envelopes_dir / f"envelope_{run_id}.json"
        envelope_state: dict[str, Any] = {
            "envelope_version": "2.2.0",
            "run_id": run_id,
            "query": query,
            "global_user_prompt": query,
            "global_ui_project_terms": global_ui_terms,
            "target_workspace": target_workspace_info,
            "mode": f"OMNI_LEVEL7PLUS_{execution_depth.upper()}",
            "status": "IN_PROGRESS",
            "think_log_ref": f"logs/think_{run_id}.jsonl",
            "context": {
                "topic_cluster": topic_cluster,
                "fast_lane": False,
                "negation_constraints": negations,
                "active_interventions": [],
            },
            "decisions": [],
            "artifacts": {},
            "stage_outputs": [],
            "final_result": {},
        }
        envelope_path.write_text(json.dumps(envelope_state, indent=2, ensure_ascii=False), encoding="utf-8")

        stage_summaries: list[dict[str, Any]] = []
        incidents: list[dict[str, Any]] = []
        simulate_error_token = "simulate_notebook_error" in q_low

        for idx, stage in enumerate(selected_ordered, start=1):
            nb_id = stage["notebook_id"]
            nb_path: Path = stage["path"]
            overrides = dict(stage.get("param_overrides") or {})
            timeout_sec = int(overrides.get("cell_timeout_sec", 60 if execution_depth == "operational" else 240))

            injected_params = {
                "GLOBAL_USER_PROMPT": query,
                "GLOBAL_UI_PROJECT_TERMS": global_ui_terms,
                "TARGET_WORKSPACE_ROOT": str(dirs["workspace_root"]),
                "ACTIVE_TARGET_FOLDER": active_folder,
                "SELECTED_FILES": selected_files,
                "TEMP_ENVELOPE_PATH": envelope_path.as_posix(),
                "LOGS_THINK_PATH": (dirs["logs_dir"] / f"think_{run_id}.jsonl").as_posix(),
                "RUN_ID": run_id,
                "STAGE_INDEX": idx,
            }

            trace.append(
                "NOTEBOOK_START",
                f"LAUF {idx}/{len(selected_ordered)}",
                f"Starte nbclient im bestehenden Zellablauf (Timeout={timeout_sec}s, Envelope in temp/).",
                notebook_id=nb_id,
            )

            t_nb = time.perf_counter_ns()
            try:
                raw_nb = nbformat.read(nb_path, as_version=4)
                code_cells = [c for c in raw_nb.cells if c.cell_type == "code" and c.source.strip()]
                if execution_depth == "full_benchmark":
                    op_cells = [
                        nbformat.v4.new_code_cell(
                            source=c.source.replace('"data" / "kb"', '"temp" / "kb_prov"')
                            .replace('"data" / "docker"', '"temp" / "docker_prov"')
                            .replace('project_root / "config"', 'project_root / "temp" / "config_prov"')
                            .replace('"logs" / "pipeline_envelopes"', '"temp" / "envelopes"')
                        )
                        for c in code_cells
                    ]
                    skipped_cells = 0
                else:
                    op_cells = []
                    skipped_cells = 0
                    for c in code_cells:
                        src = c.source
                        first_line = src.splitlines()[0] if src.splitlines() else ""
                        is_gate = "[PIPELINE_ENVELOPE_GATE]" in first_line or "UnifiedPipelineStageEnvelopeGate" in src
                        if is_gate:
                            clean_src = src.replace('"logs" / "pipeline_envelopes"', '"temp" / "envelopes"')
                            clean_src = clean_src.replace(
                                "UnifiedPipelineStageEnvelopeGate.process_envelope()",
                                "UnifiedPipelineStageEnvelopeGate.process_envelope(persist_path=_OMNI_TEMP_ENV_PATH)",
                            )
                            op_cells.append(nbformat.v4.new_code_cell(source=clean_src))
                        else:
                            skipped_cells += 1
                    if not op_cells and code_cells:
                        op_cells.append(nbformat.v4.new_code_cell(source=code_cells[-1].source))

                param_src = (
                    "# [WORKBENCH_GLOBAL_PARAMETER_INJECTION — IN-RAM ONLY]\n"
                    "from typing import Any, Dict, List, Optional, Set, Tuple\n"
                    "from pathlib import Path as _OmniPath\n"
                    "import json as _omni_json\n"
                    "try:\n"
                    "    import pandas as pd\n"
                    "except ImportError:\n"
                    "    pd = None\n"
                    "class _OperationalStageLogger:\n"
                    "    def step(self, name: str, kind: str = 'DETERMINISTIC', msg: str = '', payload: object = None) -> None:\n"
                    "        print(f'[{name}] ({kind}) {msg}')\n"
                    "LOGGER = _OperationalStageLogger()\n"
                    f"NOTEBOOK_STEM = {nb_id!r}\n"
                    f"WORKBENCH_PARAMS = {repr(injected_params)}\n"
                    "GLOBAL_USER_PROMPT = WORKBENCH_PARAMS['GLOBAL_USER_PROMPT']\n"
                    "GLOBAL_UI_PROJECT_TERMS = WORKBENCH_PARAMS['GLOBAL_UI_PROJECT_TERMS']\n"
                    "_OMNI_TEMP_ENV_PATH = _OmniPath(WORKBENCH_PARAMS['TEMP_ENVELOPE_PATH'])\n"
                    "print(f\"[WORKBENCH_CONTRACT_OK] stage={WORKBENCH_PARAMS['STAGE_INDEX']} workspace={WORKBENCH_PARAMS['TARGET_WORKSPACE_ROOT']}\")\n"
                )
                if simulate_error_token and idx == len(selected_ordered):
                    param_src += "raise RuntimeError('Simulierter Diagnose-Fehler zur Prüfung des SQL-Fehler-Triggers')\n"

                exec_nb = nbformat.v4.new_notebook(
                    cells=[nbformat.v4.new_code_cell(source=param_src), *op_cells],
                    metadata=raw_nb.metadata,
                )
                client = NotebookClient(
                    exec_nb,
                    timeout=timeout_sec,
                    kernel_name="python3",
                    resources={"metadata": {"path": str(dirs["workspace_root"])}},
                )
                client.execute()

                nb_dur_ms = round((time.perf_counter_ns() - t_nb) / 1e6, 2)
                stdout_lines: list[str] = []
                for c_idx, ex_cell in enumerate(exec_nb.cells):
                    for out in ex_cell.get("outputs", []):
                        txt = ""
                        if out.get("output_type") == "stream":
                            txt = "".join(out.get("text", "")) if isinstance(out.get("text"), list) else str(out.get("text", ""))
                        elif out.get("output_type") == "execute_result":
                            txt = str((out.get("data") or {}).get("text/plain", ""))
                        for ln in txt.splitlines():
                            clean_ln = ln.strip()
                            if clean_ln:
                                stdout_lines.append(clean_ln)
                                trace.append("NOTEBOOK_OUTPUT", "ZELL-LOG", f"Zelle {c_idx}: {clean_ln[:210]}", notebook_id=nb_id)

                stage_summaries.append(
                    {
                        "notebook_id": nb_id,
                        "status": "SUCCESS",
                        "duration_ms": nb_dur_ms,
                        "executed_cells": len(exec_nb.cells),
                        "skipped_heavy_cells": skipped_cells,
                        "stdout_lines": stdout_lines[-6:],
                    }
                )
                trace.append(
                    "NOTEBOOK_DONE",
                    "NOTEBOOK OK",
                    f"Abgeschlossen ({len(exec_nb.cells)} aktive Zellen).",
                    notebook_id=nb_id,
                    duration_ms=nb_dur_ms,
                )
            except (CellTimeoutError, CellExecutionError, Exception) as exc:
                nb_dur_ms = round((time.perf_counter_ns() - t_nb) / 1e6, 2)
                err_cat = "CELL_TIMEOUT" if isinstance(exc, CellTimeoutError) else "NOTEBOOK_EXECUTION_ERROR"
                short_err = str(exc).splitlines()[-1][:240] if str(exc).strip() else type(exc).__name__
                inc = {
                    "notebook_id": nb_id,
                    "tool_name": "nbclient.NotebookClient",
                    "error_category": err_cat,
                    "error_message": short_err,
                    "severity": 4,
                }
                incidents.append(inc)
                stage_summaries.append({"notebook_id": nb_id, "status": "ERROR", "duration_ms": nb_dur_ms, "error": short_err})
                trace.append("NOTEBOOK_ERROR", "FEHLER", f"{err_cat}: {short_err}", level="error", notebook_id=nb_id, duration_ms=nb_dur_ms)

        return {
            "topic_cluster": topic_cluster,
            "negations": negations,
            "selected_notebooks": [s["notebook_id"] for s in selected_ordered],
            "skipped_notebooks": [s["notebook_id"] for s in skipped_ordered],
            "stage_summaries": stage_summaries,
            "incidents": incidents,
            "temp_envelope_path": envelope_path.relative_to(dirs["workspace_root"]).as_posix(),
        }


class WorkbenchIntelligenceOrchestrator:
    """Main entry point receiving the explicit Workbench Push Contract and holding run state in Python RAM."""

    IGNORED_DIFF_DIRS = {".git", "_quarantaene", ".ruff_cache", "temp", "logs", "__pycache__"}

    @classmethod
    def _snapshot_target_workspace(cls, workspace_root: Path) -> dict[str, tuple[int, int]]:
        snap: dict[str, tuple[int, int]] = {}
        for p in workspace_root.rglob("*"):
            if not p.is_file():
                continue
            parts = p.relative_to(workspace_root).parts
            if parts and parts[0] in cls.IGNORED_DIFF_DIRS:
                continue
            try:
                st = p.stat()
                snap[p.relative_to(workspace_root).as_posix()] = (st.st_mtime_ns, st.st_size)
            except OSError:
                continue
        return snap

    @staticmethod
    def _detect_language_fallback(text: str) -> str:
        low = f" {text.lower()} "
        en_hits = sum(1 for w in (" the ", " and ", " how ", " what ", " please ", " without ") if w in low)
        de_hits = sum(1 for w in (" der ", " die ", " das ", " und ", " wie ", " bitte ", " nicht ", " ohne ", " welche ") if w in low)
        return "en" if en_hits > de_hits else "de"

    def execute_push_contract(self, payload: dict[str, Any]) -> dict[str, Any]:
        t_start = time.perf_counter_ns()
        run_id = str(payload.get("run_id") or f"OMNI-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}")

        # Resolve standardized global user prompt (`global_user_prompt` / `GLOBAL_USER_PROMPT` / fallback `query`)
        raw_prompt = (
            payload.get("global_user_prompt")
            or payload.get("GLOBAL_USER_PROMPT")
            or payload.get("query")
            or ""
        )
        prompt_text = str(raw_prompt).strip()
        if not prompt_text:
            return {
                "ok": False,
                "run_id": run_id,
                "error": "Kein GLOBAL_USER_PROMPT übergeben.",
                "response": "Bitte gib eine Anfrage im Eingabefeld der KI-Agent-Workbench ein.",
                "steps": [],
                "logs": [],
                "modified_files": [],
            }

        fallbacks_used: list[str] = []

        # 1. Resolve decoupled target workspace with strict containment check
        target_ws_block = payload.get("target_workspace") or payload.get("project_context") or {}
        explicit_ws_path = str(target_ws_block.get("target_path") or "").strip()
        if explicit_ws_path and Path(explicit_ws_path).is_dir():
            workspace_root = Path(explicit_ws_path).resolve()
        else:
            workspace_root = ANCHOR_PROJECT_ROOT
            if not target_ws_block:
                fallbacks_used.append("target_workspace -> Fallback auf Anker-Projektwurzel über src/-Aufstieg")

        dirs = resolve_project_directories(workspace_root)
        trace = ChronologicalThinkTraceBuffer(run_id=run_id, query=prompt_text, logs_dir=dirs["logs_dir"])

        with ACTIVE_RUNS_LOCK:
            ACTIVE_RUN_TRACES[run_id] = {
                "run_id": run_id,
                "status": "RUNNING",
                "query": prompt_text,
                "started_at": datetime.now().isoformat(timespec="milliseconds"),
                "updated_at": datetime.now().isoformat(timespec="milliseconds"),
                "steps": [],
                "logs": [],
            }

        try:
            # 2. Check explicit Push Contract fields vs. Fallback-Discovery (mark every fallback in Think!)
            if "global_user_prompt" not in payload and "GLOBAL_USER_PROMPT" not in payload:
                fallbacks_used.append("global_user_prompt fehlte -> Fallback auf Feld 'query'")

            user_language = str(payload.get("user_language") or "").strip().lower()
            if not user_language or user_language == "undetermined":
                user_language = self._detect_language_fallback(prompt_text)
                fallbacks_used.append(f"user_language fehlte -> Fallback-Spracherkennung='{user_language}'")

            global_ui_terms = payload.get("global_ui_project_terms")
            if not isinstance(global_ui_terms, dict) or not global_ui_terms:
                global_ui_terms = {
                    "workbench_keywords": [],
                    "enabled_tools": [],
                    "ui_surfaces_detected": [p.name for p in sorted((workspace_root / "ui").glob("*.html"))] if (workspace_root / "ui").is_dir() else [],
                    "hub_domain_tags": [],
                }
                fallbacks_used.append("global_ui_project_terms fehlte -> Fallback-Scan auf ui/*.html ohne Browser-RAM-Zugriff")

            source_hints = payload.get("source_hints")
            if not isinstance(source_hints, dict) or not source_hints:
                source_hints = {
                    "knowledge_dir": dirs["knowledge_root"].relative_to(workspace_root).as_posix(),
                    "sql_memory_path": dirs["sql_memory_db"].relative_to(workspace_root).as_posix(),
                    "data_dir": "data",
                    "logs_dir": "logs",
                    "temp_dir": "temp",
                }
                fallbacks_used.append("source_hints fehlten -> Fallback-Discovery über src/-Aufstieg (knowlage/, data/, logs/, temp/)")

            # Hold explicit run context in Python's own RAM + store provisional UI push snapshot in `temp/`
            run_ram_context = {
                "contract_schema": "WORKBENCH_PUSH_CONTRACT_V1",
                "run_id": run_id,
                "received_at": datetime.now().isoformat(timespec="milliseconds"),
                "orchestrator_rel_path": payload.get("orchestrator_rel_path") or ORCHESTRATOR_REL_PATH,
                "global_user_prompt": prompt_text,
                "user_language": user_language,
                "target_workspace": {
                    "root_name": target_ws_block.get("root_name") or workspace_root.name,
                    "target_path": str(workspace_root),
                    "active_folder": target_ws_block.get("active_folder") or "",
                    "selected_files": target_ws_block.get("selected_files") or [],
                },
                "global_ui_project_terms": global_ui_terms,
                "source_hints": source_hints,
                "fallbacks_used": fallbacks_used,
            }
            temp_snapshot_path = dirs["temp_dir"] / f"ui_push_snapshot_{run_id}.json"
            temp_snapshot_path.write_text(json.dumps(run_ram_context, indent=2, ensure_ascii=False), encoding="utf-8")
            temp_snapshot_rel = temp_snapshot_path.relative_to(workspace_root).as_posix()

            trace.append(
                "PUSH_CONTRACT_LOADED",
                "ÜBERGABE-VERTRAG",
                (
                    f"GLOBAL_USER_PROMPT empfangen ({len(prompt_text)} Zeichen, Sprache='{user_language}'), "
                    f"Ziel-Arbeitsbereich='{workspace_root.name}', UI-Begriffe={len(global_ui_terms.get('workbench_keywords') or [])} Keywords / "
                    f"{len(global_ui_terms.get('hub_globals_summaries') or [])} UI-Globals -> Snapshot in '{temp_snapshot_rel}'."
                ),
                details={"temp_snapshot": temp_snapshot_rel},
            )

            for fb_msg in fallbacks_used:
                trace.append(
                    "FALLBACK_DISCOVERY",
                    "FALLBACK-DISCOVERY",
                    fb_msg,
                    level="warn",
                    is_fallback=True,
                )

            snap_before = self._snapshot_target_workspace(workspace_root)

            # 3. Hardware & `data/models/` qualification + `data/` user datasets check
            hw_qual = DataModelsHardwareQualifier.qualify_hardware_and_models(
                data_dir=dirs["data_dir"],
                temp_dir=dirs["temp_dir"],
                preferred_llm=str(payload.get("selected_llm") or "auto"),
                query_word_count=len(prompt_text.split()),
                trace=trace,
            )

            # 4. Approved Statement Library lookup (`knowlage/` outside SQL subfolder)
            approved_passages = ApprovedKnowledgeLibraryReader.retrieve_relevant_passages(
                knowledge_root=dirs["knowledge_root"],
                sql_memory_dir=dirs["sql_memory_dir"],
                query=prompt_text,
            )
            trace.append(
                "KNOWLEDGE_LIBRARY_CHECK",
                "WISSENS-BIBLIOTHEK",
                (
                    f"Freigegebene Aussage-Bibliothek in '{dirs['knowledge_root'].name}/' (getrennt vom SQL-Gedächtnis): "
                    f"{len(approved_passages)} Textquelle(n) geladen."
                ),
            )

            # 5. Single SQL Long-Term Memory + Dynamic `.ipynb` Routing & Execution
            memory_engine = SqlLongTermMemoryAndSelfLearningEngine(
                sql_db_path=dirs["sql_memory_db"],
                temp_dir=dirs["temp_dir"],
                workspace_root=workspace_root,
            )
            chain_res = DynamicNotebookChainEngine.route_and_execute(
                run_id=run_id,
                query=prompt_text,
                global_ui_terms=global_ui_terms,
                target_workspace_info=run_ram_context["target_workspace"],
                dirs=dirs,
                memory_engine=memory_engine,
                execution_depth=str(payload.get("execution_depth") or "operational"),
                max_notebooks=int(payload.get("max_notebooks") or 4),
                trace=trace,
            )

            density_score = memory_engine.compute_information_density(
                query=prompt_text,
                global_ui_terms=global_ui_terms,
                selected_notebooks=chain_res["selected_notebooks"],
                negations=chain_res["negations"],
            )
            outcome_status = "ERROR" if chain_res["incidents"] else "SUCCESS"
            memory_engine.record_interaction_and_incidents(
                run_id=run_id,
                query=prompt_text,
                topic_cluster=chain_res["topic_cluster"],
                active_folder=str(run_ram_context["target_workspace"]["active_folder"]),
                selected_files=list(run_ram_context["target_workspace"]["selected_files"]),
                selected_notebooks=chain_res["selected_notebooks"],
                tools_used=["nbclient.NotebookClient", "UnifiedPipelineStageEnvelopeGate"],
                response_text=f"Completed ({outcome_status})",
                density_score=density_score,
                duration_ms=sum(float(s.get("duration_ms", 0.0)) for s in chain_res["stage_summaries"]),
                outcome_status=outcome_status,
                is_retry_or_correction=bool(payload.get("is_retry_or_correction", False)),
                incidents=chain_res["incidents"],
            )

            # 6. Autonomous SQL Self-Learning (Error Priority OR Knowledge Density)
            self_learning_res = memory_engine.evaluate_and_run_autonomous_self_learning(trace=trace)

            # 7. Final Answer Generation in User Language grounded in Workspace + Global UI Terms + Approved Library
            final_answer = self._synthesize_final_answer(
                prompt_text=prompt_text,
                user_language=user_language,
                run_ram_context=run_ram_context,
                hw_qual=hw_qual,
                approved_passages=approved_passages,
                chain_res=chain_res,
                self_learning_res=self_learning_res,
                selected_file_contents=dict(target_ws_block.get("selected_file_contents") or {}),
                workspace_root=workspace_root,
                trace=trace,
            )

            snap_after = self._snapshot_target_workspace(workspace_root)
            modified_files = [
                {"path": rel_p, "action": "created" if rel_p not in snap_before else "modified", "size_bytes": meta[1]}
                for rel_p, meta in sorted(snap_after.items())
                if rel_p not in snap_before or snap_before[rel_p] != meta
            ]

            total_ms = round((time.perf_counter_ns() - t_start) / 1e6, 2)
            trace.append(
                "RUN_FINALIZED",
                "ABSCHLUSS",
                f"Verarbeitung abgeschlossen in {total_ms:.1f} ms — Think-Protokoll dauerhaft gespiegelt nach 'logs/think_{run_id}.jsonl'.",
                duration_ms=total_ms,
            )

            final_bundle = {
                "ok": True,
                "run_id": run_id,
                "response": final_answer,
                "user_language": user_language,
                "topic_cluster": chain_res["topic_cluster"],
                "selected_notebooks": chain_res["selected_notebooks"],
                "skipped_notebooks": chain_res["skipped_notebooks"],
                "stage_summaries": chain_res["stage_summaries"],
                "fallbacks_used": fallbacks_used,
                "self_learning": self_learning_res,
                "modified_files": modified_files,
                "temp_snapshot_path": temp_snapshot_rel,
                "temp_envelope_path": chain_res["temp_envelope_path"],
                "log_file_path": f"logs/think_{run_id}.jsonl",
                "duration_ms": total_ms,
                "steps": trace.export_steps(),
                "trace": trace.export_logs(),
                "logs": trace.export_logs(),
            }
            (dirs["logs_dir"] / f"run_{run_id}.json").write_text(
                json.dumps(final_bundle, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            with ACTIVE_RUNS_LOCK:
                ACTIVE_RUN_TRACES[run_id]["status"] = "COMPLETED"
                ACTIVE_RUN_TRACES[run_id]["steps"] = final_bundle["steps"]
                ACTIVE_RUN_TRACES[run_id]["logs"] = final_bundle["logs"]
            return final_bundle

        except Exception as exc:
            total_ms = round((time.perf_counter_ns() - t_start) / 1e6, 2)
            err_msg = f"{type(exc).__name__}: {exc}"
            trace.append("FATAL_ERROR", "FEHLER", err_msg, level="error", duration_ms=total_ms, details={"tb": traceback.format_exc()[-600:]})
            with ACTIVE_RUNS_LOCK:
                if run_id in ACTIVE_RUN_TRACES:
                    ACTIVE_RUN_TRACES[run_id]["status"] = "ERROR"
            return {
                "ok": False,
                "run_id": run_id,
                "error": err_msg,
                "response": f"⚠️ Orchestrator-Fehler: {err_msg}",
                "steps": trace.export_steps(),
                "trace": trace.export_logs(),
                "logs": trace.export_logs(),
                "modified_files": [],
            }

    @staticmethod
    def _synthesize_final_answer(
        *,
        prompt_text: str,
        user_language: str,
        run_ram_context: dict[str, Any],
        hw_qual: dict[str, Any],
        approved_passages: list[dict[str, Any]],
        chain_res: dict[str, Any],
        self_learning_res: dict[str, Any],
        selected_file_contents: dict[str, str],
        workspace_root: Path,
        trace: ChronologicalThinkTraceBuffer,
    ) -> str:
        t0 = time.perf_counter_ns()
        primary_model = hw_qual["selected_primary_model"]
        lang_instruction = (
            "Respond strictly in English."
            if user_language.startswith("en")
            else "Antworte präzise, strukturiert und vollständig auf Deutsch."
        )

        ui_terms = run_ram_context["global_ui_project_terms"]
        hub_summaries = ui_terms.get("hub_globals_summaries") or []
        file_blocks: list[str] = []
        for rel_f in (run_ram_context["target_workspace"].get("selected_files") or [])[:4]:
            clean_f = str(rel_f).lstrip("/\\")
            if clean_f in selected_file_contents and selected_file_contents[clean_f]:
                file_blocks.append(f"[{clean_f}]:\n{selected_file_contents[clean_f][:700]}")
                continue
            disk_p = (workspace_root / clean_f).resolve()
            if disk_p.is_file() and workspace_root in disk_p.parents:
                with contextlib.suppress(OSError):
                    file_blocks.append(f"[{clean_f}]:\n{disk_p.read_text(encoding='utf-8', errors='replace')[:700]}")

        stage_lines = [
            f"- {s['notebook_id']} ({s['status']}, {s['duration_ms']} ms): {'; '.join(s.get('stdout_lines', [])[-2:])}"
            for s in chain_res["stage_summaries"]
        ]
        kb_lines = [f"- {p['path']}: {p['excerpt'][:260]}" for p in approved_passages]

        llm_prompt = (
            f"System: KI-Agent-Workbench Orchestrator ({ORCHESTRATOR_REL_PATH}). {lang_instruction}\n"
            "Nutze ausschließlich den übergebenen Projekt-Arbeitsbereich, die globalen UI-/Projektbegriffe, "
            "die Nutzdaten aus data/ und die freigegebene Wissensbibliothek. Respektiere alle Negationen.\n\n"
            f"GLOBAL_USER_PROMPT: {prompt_text}\n"
            f"Ziel-Projektordner: {run_ram_context['target_workspace']['root_name']} "
            f"(Aktiver Unterordner: {run_ram_context['target_workspace']['active_folder'] or '/'})\n"
            f"Globale UI- & Projekt-Begriffe: Keywords={ui_terms.get('workbench_keywords')}, "
            f"Aktive UI-Tools={ui_terms.get('enabled_tools')}\n"
            + (f"Globale UI-/Cockpit-Daten:\n" + "\n".join(str(x)[:320] for x in hub_summaries[:4]) + "\n" if hub_summaries else "")
            + (f"Nutzdateien in data/: {hw_qual.get('user_datasets')}\n" if hw_qual.get("user_datasets") else "")
            + (f"Freigegebene Wissensbibliothek:\n" + "\n".join(kb_lines) + "\n" if kb_lines else "")
            + (f"Ausgewählter Dateikontext:\n" + "\n".join(file_blocks) + "\n" if file_blocks else "")
            + "Ausgeführte Notebook-Kette:\n" + "\n".join(stage_lines) + "\n"
        )

        free_ram = float(hw_qual.get("free_ram_gb") or 2.0)
        candidate_models = [primary_model] if free_ram < 3.8 else [primary_model, "qwen2.5:1.5b"]
        if "qwen2.5:1.5b" not in candidate_models:
            candidate_models.append("qwen2.5:1.5b")

        for model_name in candidate_models:
            try:
                body = json.dumps(
                    {
                        "model": model_name,
                        "prompt": llm_prompt,
                        "stream": False,
                        "keep_alive": "5m",
                        "options": {"temperature": 0.2, "num_ctx": 2048, "num_predict": 360},
                    }
                ).encode("utf-8")
                req = urllib.request.Request(
                    f"{OLLAMA_BASE_URL}/api/generate",
                    data=body,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=22.0) as resp:
                    raw = json.loads(resp.read().decode("utf-8"))
                ans = re.sub(r"<think>[\s\S]*?</think>", "", str(raw.get("response") or ""), flags=re.IGNORECASE).strip()
                if ans:
                    dur_ms = round((time.perf_counter_ns() - t0) / 1e6, 2)
                    trace.append(
                        "FINAL_SYNTHESIS",
                        "ERGEBNIS-AUSGABE",
                        f"Endantwort in Nutzersprache ('{user_language}') durch '{model_name}' finalisiert ({len(ans)} Zeichen).",
                        duration_ms=dur_ms,
                    )
                    if self_learning_res.get("triggered") and self_learning_res.get("trigger_type") == "ERROR_SPIKE_PRIORITY":
                        ans += (
                            f"\n\n---\n🛡️ **SQL-Selbstlern-Gegenmaßnahme (`{self_learning_res['cycle_id']}`):** "
                            f"Routing-Gewichte & Guardrails im SQL-Gedächtnis aktualisiert (Fix-Entwurf in `{self_learning_res.get('provisional_draft_in_temp')}`)."
                        )
                    return ans
            except Exception:
                continue

        dur_ms = round((time.perf_counter_ns() - t0) / 1e6, 2)
        trace.append(
            "FINAL_SYNTHESIS_FALLBACK",
            "FALLBACK-SYNTHESE",
            "Kein lokales Ollama-Sprachmodell erreichbar — gebe verifizierte Notebook-Zusammenfassung aus.",
            level="warn",
            duration_ms=dur_ms,
            is_fallback=True,
        )
        return (
            f"**Verifizierte Auswertung ({run_ram_context['target_workspace']['root_name']})**\n"
            f"- **Ausgeführte Notebooks:** `{', '.join(chain_res['selected_notebooks'])}`\n"
            f"- **Thema:** `{chain_res['topic_cluster']}`"
        )


GLOBAL_WORKBENCH_ORCHESTRATOR = WorkbenchIntelligenceOrchestrator()


class WorkbenchBridgeHttpHandler(BaseHTTPRequestHandler):
    """Serves `ui/ki_agent_workbanch.html`, `Container-Hub.html`, Boot-Check verification & Orchestration API."""

    def log_message(self, fmt: str, *args: Any) -> None:
        return

    def _send_cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")

    def _send_json(self, code: int, payload: dict[str, Any]) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self._send_cors()
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._send_cors()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == "/api/myomni/health":
            dirs = resolve_project_directories(ANCHOR_PROJECT_ROOT)
            mem = SqlLongTermMemoryAndSelfLearningEngine(dirs["sql_memory_db"], dirs["temp_dir"], ANCHOR_PROJECT_ROOT)
            nbs = sorted(p.name for p in dirs["notebooks_dir"].glob("*.ipynb"))
            self._send_json(
                200,
                {
                    "ok": True,
                    "orchestrator_rel_path": ORCHESTRATOR_REL_PATH,
                    "anchor_project_root": str(ANCHOR_PROJECT_ROOT),
                    "notebooks_dir": dirs["notebooks_dir"].relative_to(ANCHOR_PROJECT_ROOT).as_posix(),
                    "notebooks_count": len(nbs),
                    "memory": mem.get_dashboard_stats(),
                },
            )
            return

        if path == "/api/myomni/verify-agent":
            rel_raw = (qs.get("path") or [""])[0].strip().lstrip("/\\")
            if not rel_raw:
                self._send_json(200, {"ok": True, "exists": False, "reason": "empty_path"})
                return
            cand = (ANCHOR_PROJECT_ROOT / rel_raw).resolve()
            is_inside = ANCHOR_PROJECT_ROOT in cand.parents or cand == ANCHOR_PROJECT_ROOT
            exists = bool(is_inside and cand.is_file() and cand.suffix.lower() == ".py")
            self._send_json(
                200,
                {
                    "ok": True,
                    "exists": exists,
                    "rel_path": cand.relative_to(ANCHOR_PROJECT_ROOT).as_posix() if exists else rel_raw,
                    "file_name": cand.name if exists else Path(rel_raw).name,
                },
            )
            return

        if path.startswith("/api/myomni/status/"):
            run_id = path.rsplit("/", 1)[-1]
            with ACTIVE_RUNS_LOCK:
                st = ACTIVE_RUN_TRACES.get(run_id)
            self._send_json(200, {"ok": True, "found": bool(st), **(st or {"run_id": run_id, "steps": [], "logs": []})})
            return

        # Serve standalone Workbench (`/` -> `ui/ki_agent_workbanch.html`) and sibling UI/project files safely
        rel_target = "ui/ki_agent_workbanch.html" if path == "/" else path.lstrip("/")
        if rel_target == "ki_agent_workbanch.html" and (ANCHOR_PROJECT_ROOT / "ui" / "ki_agent_workbanch.html").is_file():
            rel_target = "ui/ki_agent_workbanch.html"

        target_file = (ANCHOR_PROJECT_ROOT / rel_target).resolve()
        if (ANCHOR_PROJECT_ROOT in target_file.parents or target_file == ANCHOR_PROJECT_ROOT) and target_file.is_file():
            data = target_file.read_bytes()
            mime, _ = mimetypes.guess_type(str(target_file))
            self.send_response(200)
            self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8" if (mime or "").startswith("text/") or target_file.suffix in (".json", ".js") else (mime or "application/octet-stream"))
            self.send_header("Content-Length", str(len(data)))
            self._send_cors()
            self.end_headers()
            self.wfile.write(data)
            return

        self._send_json(404, {"ok": False, "error": f"Not found: {path}"})

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError as exc:
            self._send_json(400, {"ok": False, "error": f"Invalid JSON: {exc}"})
            return

        if path == "/api/myomni/locate-agent":
            file_name = str(payload.get("file_name") or "").strip()
            hint_rel = str(payload.get("rel_path_hint") or "").strip().replace("\\", "/").lstrip("/")
            size_bytes = payload.get("size_bytes")
            matches: list[Path] = []
            if hint_rel:
                cand = (ANCHOR_PROJECT_ROOT / hint_rel).resolve()
                if ANCHOR_PROJECT_ROOT in cand.parents and cand.is_file() and cand.suffix.lower() == ".py":
                    matches.append(cand)
            if not matches and file_name:
                for py_p in sorted(ANCHOR_SRC_DIR.rglob("*.py")):
                    if py_p.name == file_name:
                        matches.append(py_p)
                if len(matches) > 1 and isinstance(size_bytes, int):
                    sized = [m for m in matches if m.stat().st_size == size_bytes]
                    if sized:
                        matches = sized
            if matches:
                best = matches[0]
                rel_p = best.relative_to(ANCHOR_PROJECT_ROOT).as_posix()
                self._send_json(200, {"ok": True, "found": True, "rel_path": rel_p, "file_name": best.name})
            else:
                self._send_json(200, {"ok": True, "found": False, "file_name": file_name})
            return

        if path == "/api/myomni/orchestrate":
            res = GLOBAL_WORKBENCH_ORCHESTRATOR.execute_push_contract(payload)
            self._send_json(200 if res.get("ok") else 500, res)
            return

        self._send_json(404, {"ok": False, "error": f"Unknown POST endpoint: {path}"})


def run_server(host: str = "127.0.0.1", port: int = 8765) -> None:
    server = ThreadingHTTPServer((host, port), WorkbenchBridgeHttpHandler)
    print(
        f"[Omni Level-7+ Orchestrator] Aktiv auf http://{host}:{port}/ui/ki_agent_workbanch.html "
        f"| Skript: {ORCHESTRATOR_REL_PATH} | Root: {ANCHOR_PROJECT_ROOT}",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Omni Level-7+ Orchestrator for KI-Agent-Workbench")
    parser.add_argument("--serve", action="store_true", help="Run local HTTP bridge for ui/ki_agent_workbanch.html")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--prompt", "--query", dest="prompt", help="Execute a single GLOBAL_USER_PROMPT via CLI")
    parser.add_argument("--workspace", default="", help="Allowed target workspace path")
    parser.add_argument("--active-folder", default="")
    parser.add_argument("--selected-files", nargs="*", default=[])
    parser.add_argument("--execution-depth", choices=("operational", "full_benchmark"), default="operational")
    parser.add_argument("--retry", action="store_true")
    args = parser.parse_args()

    if args.serve:
        run_server(host=args.host, port=args.port)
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
        out = GLOBAL_WORKBENCH_ORCHESTRATOR.execute_push_contract(payload)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0 if out.get("ok") else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
