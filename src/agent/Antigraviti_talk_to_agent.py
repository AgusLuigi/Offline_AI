#!/usr/bin/env python3
"""Pure External HTTP Chat Bridge for Antigraviti <-> MyOmni Orchestrator (`127.0.0.1:8765`).

================================================================================
[AI_ARCHITECTURE_NOTE — STRICT EXTERNAL SUPERVISOR BRIDGE CONTRACT (READ FIRST!)]
================================================================================
MANDATORY GOVERNANCE RULES FOR ALL CURRENT AND FUTURE AI ASSISTANTS:

1. PURE COMMUNICATION PIPE ONLY (ZERO WORKFLOW / NODE BLOAT):
   - `src/agent/Antigraviti_talk_to_agent.py` is STRICTLY a thin, stateless CLI
     chat & status client used by an external AI supervisor (Antigraviti) to
     send natural chat messages (`--say "..."`), approve drafts (`--approve`),
     or read queue status (`--status`, `--wait-idle`) on the running local
     Offline_AI service (`http://127.0.0.1:8765`).
   - NEVER add hardcoded task workflows, benchmark suites, domain heuristics,
     synthetic test scripts, or custom orchestration "nodes" into this file!

2. FORBIDDEN WORK TARGET (NEVER LET THE OFFLINE AGENT WORK ON THIS FILE!):
   - This file belongs to the external supervisor channel, NOT to the user's
     Offline_AI intellect or UI product.
   - NEVER pass `src/agent/Antigraviti_talk_to_agent.py` in `selected_files` and
     NEVER instruct the Offline_AI agent to inspect, modify, refactor, or score
     this file!
   - The Offline_AI agent MUST work EXCLUSIVELY on:
       a) Its own segmented `.ipynb` intellect (`notebooks/level_7_plus/*.ipynb`)
       b) Its thin process starter (`src/agent/level_7_plus/myomni_orchestrator.py`)
       c) The human user's real UIs and own modules (`Container-Hub.html`,
          `ui/ki_agent_workbanch.html`, `finanz_cockpit/`, `trading_cockpit/`,
          and user-provided modules in the workspace).

3. STRICT MEMORY ORIGIN SEPARATION (`human_user` vs. `supervisor_bridge`):
   - Every HTTP request sent through this script automatically sets:
       * `query_origin = "supervisor_bridge"`
       * `query_id = "QRY-SUP-..."`
       * HTTP header `X-Omni-Query-Origin: supervisor_bridge`
   - SQLite `user_query` stores these under `query_origin = 'supervisor_bridge'`
     so Stage-3 historical clustering, habit mining, and predictive UI
     autocomplete (`data/predictive_ui_autocomplete_model.json`) learn 100%
     EXCLUSIVELY from real human user interactions (`query_origin = 'human_user'`)
     and are NEVER contaminated by external supervisor prompts!
================================================================================
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve()
WORKSPACE_ROOT = SCRIPT_PATH.parents[2]
BASE_URL = "http://127.0.0.1:8765"


def post_json(url: str, payload: dict, timeout: float = 420.0) -> tuple[int, dict]:
    """Sends a JSON POST request tagged strictly as `supervisor_bridge`."""
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-Omni-Query-Origin": "supervisor_bridge",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as he:
        raw = he.read().decode("utf-8", errors="replace")
        try:
            return he.code, json.loads(raw)
        except Exception:
            return he.code, {"ok": False, "raw_error": raw}


def get_json(url: str, timeout: float = 30.0) -> dict:
    """Fetches JSON status from a read-only GET endpoint on the local orchestrator."""
    req = urllib.request.Request(url, headers={"X-Omni-Query-Origin": "supervisor_bridge"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def send_supervisor_chat_message(prompt_text: str, *, selected_files: list[str] | None = None) -> dict:
    """Sends a single chat message to `/api/myomni/orchestrate` as `supervisor_bridge`
    while strictly forbidding `Antigraviti_talk_to_agent.py` in `selected_files`."""
    safe_files = [
        f for f in (selected_files or ["Container-Hub.html", "ui/ki_agent_workbanch.html"])
        if "antigraviti_talk_to_agent" not in f.lower()
    ]
    sup_qid = f"QRY-SUP-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:6]}"
    payload = {
        "query_id": sup_qid,
        "query_origin": "supervisor_bridge",
        "global_user_prompt": prompt_text,
        "user_language": "de",
        "execution_depth": "operational",
        "target_workspace": {
            "root_name": WORKSPACE_ROOT.name,
            "target_path": str(WORKSPACE_ROOT),
            "selected_files": safe_files,
        },
    }
    t0 = time.perf_counter()
    code, res = post_json(f"{BASE_URL}/api/myomni/orchestrate", payload)
    wall_s = round(time.perf_counter() - t0, 2)
    print(f"[BRIDGE HTTP {code} in {wall_s}s | mode={res.get('butler_mode')} | origin=supervisor_bridge]")
    print(res.get("response") or "")
    return res


def wait_until_worker_idle(timeout_s: float = 480.0) -> dict:
    """Waits until `GLOBAL_GOAL_MICROSTEP_WORKER` finishes open/running SQL goals."""
    t0 = time.perf_counter()
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        q = get_json(f"{BASE_URL}/api/myomni/todo-queue")
        c = q.get("counts") or {}
        busy = bool(q.get("worker_busy"))
        elapsed = round(time.perf_counter() - t0, 1)
        print(
            f"[WAIT +{elapsed}s] busy={busy} | DRAFT={c.get('DRAFT', 0)} | OPEN={c.get('OPEN', 0)} | "
            f"RUNNING={c.get('RUNNING', 0)} | DONE={c.get('DONE', 0)} | FAILED={c.get('FAILED', 0)}",
            flush=True,
        )
        if not busy and int(c.get("OPEN", 0)) == 0 and int(c.get("RUNNING", 0)) == 0:
            return q
        time.sleep(3.0)
    raise TimeoutError(f"Worker still busy after {timeout_s}s.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Pure External HTTP Chat Bridge to MyOmni Orchestrator")
    parser.add_argument("--say", help="Send a chat message to the running MyOmni Orchestrator")
    parser.add_argument("--approve", action="store_true", help="Send short start confirmation ('Los') to start DRAFT goals")
    parser.add_argument("--wait-idle", action="store_true", help="Wait after sending/approving until background worker finishes")
    parser.add_argument("--timeout", type=float, default=480.0, help="Max seconds to wait for --wait-idle")
    parser.add_argument("--status", action="store_true", help="Print current SQL To-Do queue status")
    parser.add_argument("--files", nargs="*", default=None, help="Optional user UI/notebook files in workspace scope")
    args = parser.parse_args()

    if args.say:
        send_supervisor_chat_message(args.say, selected_files=args.files)
    if args.approve:
        send_supervisor_chat_message("Los", selected_files=args.files)
    if args.wait_idle:
        wait_until_worker_idle(timeout_s=args.timeout)
    if args.status or (not args.say and not args.approve and not args.wait_idle):
        print(json.dumps(get_json(f"{BASE_URL}/api/myomni/todo-queue"), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
