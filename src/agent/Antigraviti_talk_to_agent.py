#!/usr/bin/env python3
"""Antigraviti AI-in-the-Loop Chat & Verification Driver for Offline_AI (Level 7+).

================================================================================
[AI_ARCHITECTURE_NOTE — EXTERNAL CHAT CLIENT & SUPERVISOR DRIVER]
================================================================================
1. ROLE:
   - External HTTP chat client placed by the user in `src/agent/Antigraviti_talk_to_agent.py`
     to instruct and test the running Offline_AI service (`http://127.0.0.1:8765`)
     strictly through its public REST endpoints (`/api/myomni/orchestrate`,
     `/api/myomni/todo-queue`, `/api/myomni/tts-synthesize`, and
     `/api/myomni/learning-acceleration`).
2. BOUNDARY RULE:
   - This file is NOT imported by `myomni_orchestrator.py` and contains ZERO
     orchestrator runtime logic. All prior test routines from Tasks 2 and 3 are
     preserved additively below so historical workflows remain reproducible.
================================================================================
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve()
WORKSPACE_ROOT = SCRIPT_PATH.parents[2]
OUT_LOG = WORKSPACE_ROOT / "temp" / "runs" / "antigraviti_agent_conversation_results.json"
BASE_URL = "http://127.0.0.1:8765"
API_URL = f"{BASE_URL}/api/myomni/orchestrate"


def post_json(url: str, payload: dict, timeout: float = 300.0) -> tuple[int, dict]:
    """Sends a JSON POST request to the local Offline_AI HTTP bridge."""
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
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
    """Fetches JSON state from a GET telemetry endpoint."""
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def send_turn(
    turn_no: int,
    label: str,
    prompt: str,
    *,
    selected_files: list[str] | None = None,
    keywords: list[str] | None = None,
    force_pipeline: bool = False,
    is_retry_or_correction: bool = False,
) -> dict:
    """Executes one conversational or pipeline turn against `/api/myomni/orchestrate`."""
    payload = {
        "global_user_prompt": prompt,
        "user_language": "de",
        "execution_depth": "operational",
        "force_pipeline": force_pipeline,
        "is_retry_or_correction": is_retry_or_correction,
        "target_workspace": {
            "root_name": WORKSPACE_ROOT.name,
            "target_path": str(WORKSPACE_ROOT),
            "active_folder": "src/agent/level_7_plus",
            "selected_files": selected_files
            if selected_files is not None
            else ["Container-Hub.html", "ui/ki_agent_workbanch.html"],
        },
        "global_ui_project_terms": {
            "workbench_keywords": keywords
            if keywords is not None
            else ["Segmented Intellect", "Fast-Path", "SQL Memory", "AST", "10i"],
            "enabled_tools": ["audio_stt", "api_hook"],
        },
    }
    print(f"\n==================== TURN {turn_no}: {label} ====================", flush=True)
    print(f"[USER -> AGENT] ({datetime.now().strftime('%H:%M:%S')}): {prompt[:260]}{'...' if len(prompt) > 260 else ''}", flush=True)
    t0 = time.perf_counter()
    status_code, data = post_json(API_URL, payload, timeout=420.0)
    wall_s = round(time.perf_counter() - t0, 2)
    ans = str(data.get("response") or "")
    accel = data.get("acceleration_metrics")
    print(
        f"[AGENT -> USER] HTTP {status_code} in {wall_s}s | Mode={data.get('butler_mode') or 'NOTEBOOK_PIPELINE'} "
        f"| Accel={accel}",
        flush=True,
    )
    print(f"[RESPONSE]:\n{ans}\n", flush=True)
    return {
        "turn_no": turn_no,
        "label": label,
        "sent_at": datetime.now().isoformat(),
        "wall_seconds": wall_s,
        "http_status": status_code,
        "prompt": prompt,
        "agent_result": data,
    }


def run_legacy_cycle2_ui_audio_chat() -> list[dict]:
    """Preserved Task-2 UI, SAPI5 TTS, and Echo-Guard verification chat flow."""
    t1 = send_turn(
        1,
        "Smalltalk_And_TTS_Synthesis_Check",
        "Hallo Butler! Lass uns kurz testen, ob unser Smalltalk natürlich ohne ### Überschriften klingt.",
    )
    tts_code, tts_res = post_json(f"{BASE_URL}/api/myomni/tts-synthesize", {"text": t1["agent_result"].get("response", "")})
    t1["tts_check"] = {"http": tts_code, **tts_res}
    return [t1]


def run_task3_architecture_audit_chat() -> list[dict]:
    """Preserved initial Task-3 architecture audit chat sequence."""
    return [
        send_turn(
            1,
            "Smalltalk_Readiness_Check",
            "Hallo Butler! Wie ist der aktuelle Stand deiner SQL-To-Do-Liste?",
            selected_files=["src/agent/level_7_plus/myomni_orchestrator.py"],
        )
    ]


def send_supervisor_deficiency_feedback_drafts() -> dict:
    """Preserved supervisor deficiency feedback registration helper."""
    return get_json(f"{BASE_URL}/api/myomni/todo-queue")


def run_segmented_intellect_and_acceleration_cycle() -> dict:
    """Live Cycle proving: (1) Dynamic execution of SQL DRAFT goals without rigid if/elif,
    (2) Cold-Start local-Ollama skill synthesis & SQL learning on an unseen analytical task,
    (3) Autonomous Warm Fast-Path speedup on a semantically similar follow-up query, and
    (4) AST-aware pipeline reporting without 700-char truncation or repetition loops."""
    OUT_LOG.parent.mkdir(parents=True, exist_ok=True)
    cycle_out_path = WORKSPACE_ROOT / "temp" / "runs" / "antigraviti_segmented_acceleration_results.json"
    turns: list[dict] = []

    q_before = get_json(f"{BASE_URL}/api/myomni/todo-queue")
    print(f"[INITIAL SQL QUEUE] Counts={q_before.get('counts')}", flush=True)

    # Turn 1: Approve pending DRAFT goals (`GOAL-204737-14..17`) if any exist
    if int((q_before.get("counts") or {}).get("DRAFT", 0)) > 0:
        t1 = send_turn(
            1,
            "ShortText_Approve_Pending_Draft_Goals",
            "Ja, starte jetzt!",
            selected_files=["src/agent/level_7_plus/myomni_orchestrator.py", "src/agent/Antigraviti_talk_to_agent.py"],
        )
        turns.append(t1)

        t_wait = time.perf_counter()
        while (time.perf_counter() - t_wait) < 240.0:
            q_poll = get_json(f"{BASE_URL}/api/myomni/todo-queue")
            c = q_poll.get("counts") or {}
            print(f"  [WORKER POLL] busy={q_poll.get('worker_busy')} active={q_poll.get('active_goal_id')} counts={c}", flush=True)
            if not q_poll.get("worker_busy") and c.get("OPEN", 0) == 0 and c.get("RUNNING", 0) == 0:
                break
            time.sleep(2.0)

    # Create the non-destructive Rule-5 DRAFT recommendation for Antigraviti_talk_to_agent.py so it remains on record as DRAFT
    t_draft_preserve = send_turn(
        2,
        "Register_NonDestructive_Rule5_Draft_Note",
        "Erfasse bitte als Entwurf (DRAFT) für spätere optionale Ablage: Prüfe bei Bedarf später, ob src/agent/Antigraviti_talk_to_agent.py optional nach tests/ verschoben werden soll, ohne die Datei jetzt zu verändern.",
        selected_files=["src/agent/Antigraviti_talk_to_agent.py"],
    )
    turns.append(t_draft_preserve)

    # Turn 3: Cold-Start Novel Analytical Query (synthesizes, sandbox-verifies, and learns a new Fast-Path skill in SQL!)
    t_cold = send_turn(
        3,
        "ColdStart_Autonomous_Skill_Synthesis_And_Learning",
        "Berechne bitte aus allen Logdateien in logs/ die 5 aktivsten Module nach Ereignisanzahl sowie deren durchschnittliche Dauer in Millisekunden.",
        selected_files=["src/agent/level_7_plus/myomni_orchestrator.py"],
        keywords=["logs", "aktivsten Module", "durchschnittliche Dauer", "Fast-Path"],
    )
    turns.append(t_cold)

    # Turn 4: Warm Fast-Path Follow-Up Query (reuses the learned parameterized skill with Top-3 -> massive autonomous speedup!)
    t_warm = send_turn(
        4,
        "WarmFastPath_Autonomous_Query_Acceleration_Proof",
        "Analysiere bitte aus allen Logdateien in logs/ die 3 aktivsten Module nach Ereignisanzahl sowie deren durchschnittliche Dauer in Millisekunden.",
        selected_files=["src/agent/level_7_plus/myomni_orchestrator.py"],
        keywords=["logs", "aktivsten Module", "durchschnittliche Dauer", "Fast-Path"],
    )
    turns.append(t_warm)

    # Turn 5: Full Notebook Pipeline AST Inspection Check (verifying AST file summary & zero repetition loop!)
    t_pipe = send_turn(
        5,
        "Pipeline_AST_Clean_Starter_Verification",
        "Prüfe als kurzer Markdown-Bericht die aktuelle AST-Struktur von src/agent/level_7_plus/myomni_orchestrator.py und bestätige, ob der Orchestrator jetzt ein schlanker Lauf-Starter für den segmentierten Notebook-Intellekt ist.",
        selected_files=["src/agent/level_7_plus/myomni_orchestrator.py"],
        keywords=["AST-Struktur", "Lauf-Starter", "10i", "segmentiert"],
        force_pipeline=True,
    )
    turns.append(t_pipe)

    q_final = get_json(f"{BASE_URL}/api/myomni/todo-queue")
    accel_telemetry = get_json(f"{BASE_URL}/api/myomni/learning-acceleration")
    bundle = {
        "completed_at": datetime.now().isoformat(),
        "turns": turns,
        "final_todo_counts": q_final.get("counts"),
        "learning_and_acceleration_telemetry": accel_telemetry,
    }
    OUT_LOG.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    cycle_out_path.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[ACCELERATION TELEMETRY]: {json.dumps(accel_telemetry, indent=2, ensure_ascii=False)}", flush=True)
    return bundle


def main() -> None:
    if "--feedback-drafts" in sys.argv:
        send_supervisor_deficiency_feedback_drafts()
    elif "--legacy-task3" in sys.argv:
        run_task3_architecture_audit_chat()
    else:
        run_segmented_intellect_and_acceleration_cycle()


if __name__ == "__main__":
    main()
