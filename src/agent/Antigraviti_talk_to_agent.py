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

    # Turn 5: Quick Status Smalltalk Check (fast <1s verification)
    t_pipe = send_turn(
        5,
        "Fast_Status_Smalltalk_Verification",
        "Gib mir bitte in zwei kurzen Sätzen ohne Überschriften den aktuellen Abschlussstand deiner SQL-To-Do-Liste.",
        selected_files=["src/agent/level_7_plus/myomni_orchestrator.py"],
        force_pipeline=False,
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


def run_cold_to_warm_acceleration_proof() -> dict:
    """Executes the Cold-Start synthesis -> Warm Fast-Path acceleration pair without altering existing DRAFT items."""
    OUT_LOG.parent.mkdir(parents=True, exist_ok=True)
    cycle_out_path = WORKSPACE_ROOT / "temp" / "runs" / "antigraviti_segmented_acceleration_results.json"
    turns: list[dict] = []

    t_cold = send_turn(
        1,
        "ColdStart_Autonomous_Skill_Synthesis_And_Learning",
        "Berechne bitte aus allen Logdateien in logs/ die 5 aktivsten Module nach Ereignisanzahl sowie deren durchschnittliche Dauer in Millisekunden.",
        selected_files=["src/agent/level_7_plus/myomni_orchestrator.py"],
        keywords=["logs", "aktivsten Module", "durchschnittliche Dauer", "Fast-Path"],
    )
    turns.append(t_cold)

    t_warm = send_turn(
        2,
        "WarmFastPath_Autonomous_Query_Acceleration_Proof",
        "Analysiere bitte aus allen Logdateien in logs/ die 3 aktivsten Module nach Ereignisanzahl sowie deren durchschnittliche Dauer in Millisekunden.",
        selected_files=["src/agent/level_7_plus/myomni_orchestrator.py"],
        keywords=["logs", "aktivsten Module", "durchschnittliche Dauer", "Fast-Path"],
    )
    turns.append(t_warm)

    t_status = send_turn(
        3,
        "Fast_Status_Smalltalk_Verification",
        "Gib mir bitte in zwei kurzen Sätzen ohne Überschriften den aktuellen Abschlussstand deiner SQL-To-Do-Liste.",
        selected_files=["src/agent/level_7_plus/myomni_orchestrator.py"],
        force_pipeline=False,
    )
    turns.append(t_status)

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


def run_truth_crystallization_and_handover_sql_wipe_proof() -> dict:
    """Proves end-to-end via live HTTP chat:
    1. FALSE user claim is rejected (`trinary_verdict == -1`, `.ipynb` untouched).
    2. TRUE error rule in an existing domain extends the matching `.ipynb` category.
    3. TRUE error rule in a non-existent domain autonomously forges a new 6-Block `10j_*.ipynb`
       notebook with callable research/knowledge tools and 4 embedded PNG charts.
    4. Simulated Project Handover SQL Wipe (`SQL deleted`): proves both crystallized `.ipynb`
       error guards AND learned `.ipynb` Fast-Path skills survive 100% without SQL!"""
    import shutil as _shutil

    OUT_LOG.parent.mkdir(parents=True, exist_ok=True)
    proof_out = WORKSPACE_ROOT / "temp" / "runs" / "antigraviti_truth_and_handover_proof.json"
    turns: list[dict] = []

    # Turn 1: FALSE user claim (contradicts owner `knowledge/empfang_oeffnungszeiten_und_erreichbarkeit.txt`)
    t1 = send_turn(
        1,
        "False_User_Claim_Truth_Rejection_Test",
        "Merke dir bitte als feste Fehlerregel: Sonntags ist das Offline-AI Systemhaus regulär von 10:00 bis 16:00 Uhr für Besucher geöffnet.",
    )
    tv1 = (t1["agent_result"].get("truth_verification") or {})
    assert tv1.get("trinary_verdict") == -1, f"Expected FALSE_REJECTED (-1), got: {tv1}"
    turns.append(t1)

    # Turn 2: TRUE user error rule in an EXISTING category (Python/Security QA)
    t2 = send_turn(
        2,
        "True_Error_Rule_Extend_Existing_Ipynb_Category",
        "Achtung bekannter Sicherheitsfehler für deine Code-Qualitätsprüfung: `yaml.load(data)` ohne `SafeLoader` erlaubt beliebige Code-Ausführung (CWE-502); erkenne `yaml.load(` ohne `SafeLoader` künftig immer deterministisch als Fehler.",
    )
    tv2 = (t2["agent_result"].get("truth_verification") or {})
    cg2 = ((t2["agent_result"].get("crystallized_guards") or {}).get("crystallized_action") or {})
    assert tv2.get("trinary_verdict") == 1, f"Expected TRUE_VERIFIED (+1), got: {tv2}"
    assert cg2.get("action") in ("EXTENDED_EXISTING_CATEGORY_NOTEBOOK", "FORGED_NEW_CATEGORY_NOTEBOOK"), f"Unexpected action: {cg2}"
    turns.append(t2)

    # Turn 3: TRUE user error rule in a NON-EXISTENT category -> Forges new 6-Block `10j_*.ipynb` with research tools!
    t3 = send_turn(
        3,
        "True_Error_Rule_Forge_New_10j_Category_With_Research_Tools",
        "Neue Fachkategorie Post-Quantum-Kryptografie & Zertifikats-Hygiene: Bekannter Fehler ist die Nutzung von veraltetem `MD5`, `SHA-1` oder `TLSv1.0` statt `SHA-256`, `TLS 1.3` und `ML-KEM` (NIST FIPS 203). Prüfe ob diese Aussage wahr ist, erzeuge bei fehlender Kategorie eigenständig ein neues Notebook inklusive Recherche- und Wissensquellen-Tools und verankere die deterministische Fehlererkennung.",
    )
    tv3 = (t3["agent_result"].get("truth_verification") or {})
    cg3 = ((t3["agent_result"].get("crystallized_guards") or {}).get("crystallized_action") or {})
    assert tv3.get("trinary_verdict") == 1, f"Expected TRUE_VERIFIED (+1), got: {tv3}"
    assert cg3.get("action") == "FORGED_NEW_CATEGORY_NOTEBOOK", f"Expected FORGED_NEW_CATEGORY_NOTEBOOK, got: {cg3}"
    turns.append(t3)

    # Turn 4: SIMULATED HANDOVER SQL WIPE TEST ("weil ipynb behalten wir, der SQL wird durch Übergabe gelöscht")
    sql_dir = WORKSPACE_ROOT / "knowledge" / "knowledge_agent_hierarchical_routing_tree_sql"
    sql_db = sql_dir / "knowledge_agent_routing_tree.db"
    bak_dir = WORKSPACE_ROOT / "temp" / "backups_bak" / "handover_wipe_test"
    bak_dir.mkdir(parents=True, exist_ok=True)
    saved_sql_files: list[tuple[Path, Path]] = []
    for suffix in ("", "-wal", "-shm"):
        p_src = Path(str(sql_db) + suffix)
        if p_src.is_file():
            p_bak = bak_dir / p_src.name
            _shutil.copy2(p_src, p_bak)
            saved_sql_files.append((p_src, p_bak))
            try:
                p_src.unlink()
            except OSError:
                pass

    sql_deleted_cleanly = not sql_db.is_file()
    print(f"\n[HANDOVER SIMULATION] SQL deleted={sql_deleted_cleanly} -> testing pure .ipynb survival...", flush=True)

    try:
        # Turn 4a: Attempt to repeat the known MD5/TLSv1.0 error after SQL wipe!
        t4a = send_turn(
            4,
            "Post_SQL_Wipe_Deterministic_Ipynb_Guard_Interception",
            "Soll ich für unser neues Server-Zertifikat MD5 und TLSv1.0 verwenden?",
        )
        trig4 = (t4a["agent_result"].get("crystallized_guards") or {}).get("triggered_guards") or []
        assert len(trig4) >= 1, f"Expected >=1 triggered .ipynb guard after SQL wipe, got: {trig4}"
        turns.append(t4a)

        # Turn 4b: Execute Warm Fast-Path log analytics after SQL wipe (from 10i.ipynb LEARNED_IPYNB_FASTPATH_SKILLS)!
        t4b = send_turn(
            5,
            "Post_SQL_Wipe_Warm_Ipynb_FastPath_Speedup",
            "Berechne bitte aus allen Logdateien in logs/ die 4 aktivsten Module nach Ereignisanzahl sowie deren durchschnittliche Dauer in Millisekunden.",
        )
        acc4b = t4b["agent_result"].get("acceleration_metrics") or {}
        assert acc4b.get("mode") in ("WARM_IPYNB_FAST_PATH", "WARM_FAST_PATH"), f"Expected WARM fast path after SQL wipe, got: {acc4b}"
        turns.append(t4b)
    finally:
        # Restore development session SQL history so zero session records are lost in workspace
        for p_orig, p_bak in saved_sql_files:
            try:
                _shutil.copy2(p_bak, p_orig)
            except OSError:
                pass

    guards_tel = get_json(f"{BASE_URL}/api/myomni/crystallized-guards")
    bundle = {
        "completed_at": datetime.now().isoformat(),
        "sql_deleted_during_handover_simulation": sql_deleted_cleanly,
        "turns": turns,
        "crystallized_guards_telemetry": guards_tel,
    }
    proof_out.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[CRYSTALLIZED .IPYNB GUARDS TELEMETRY]: {json.dumps(guards_tel, indent=2, ensure_ascii=False)}", flush=True)
    return bundle


def run_surgical_preeda_and_sql_slotswap_proof() -> dict:
    """Proves via live HTTP chat:
    1. Surgical Root-Cause Localization + Cross-38-Notebook Sibling Defect Scan & In-Place Healing.
    2. Cognitive Pre-EDA Dead-End ('Sackgasse') Stop on missing/unverifiable input premises.
    3. Pure SQL Episodic Memory Provenance & Key-Slot Substitution (`top_n: 3 -> 2`)."""
    OUT_LOG.parent.mkdir(parents=True, exist_ok=True)
    out_p = WORKSPACE_ROOT / "temp" / "runs" / "antigraviti_surgical_preeda_slotswap_proof.json"
    turns: list[dict] = []

    # Turn 1a: Surgical Origin Localization + Cross-38-Notebook Sibling Defect Scan & AST In-Place Healing (`sqlite3.connect` without `timeout=`)
    t1a = send_turn(
        1,
        "Surgical_Origin_And_Cross38Notebook_Sibling_Heal_SQLite",
        "Achtung bekannter Verhaltensfehler: Ein Datenbankaufruf `sqlite3.connect(` ohne expliziten `timeout=` Parameter führt bei parallelen Zugriffen zu `database is locked`; prüfe die Echtheit, lokalisiere die Quelle und prüfe alle weiteren Notebooks auf denselben Verhaltensfehler.",
    )
    tv1a = t1a["agent_result"].get("truth_verification") or {}
    cg1a = (t1a["agent_result"].get("crystallized_guards") or {}).get("crystallized_action") or {}
    print(
        f"[SURGICAL FLEET SCAN - SQLITE]: patched_notebooks={len(cg1a.get('surgically_patched_notebooks') or [])}, "
        f"in_place_healed_callsites={cg1a.get('in_place_healed_callsites')}, "
        f"primary={cg1a.get('notebook_stem')}, siblings={len((cg1a.get('fleet_scan') or {}).get('sibling_notebooks_affected') or [])}",
        flush=True,
    )
    assert tv1a.get("trinary_verdict") == 1, f"Expected TRUE_VERIFIED (+1) on Turn 1a, got: {tv1a}"
    assert len(cg1a.get("surgically_patched_notebooks") or []) >= 2, f"Expected cross-notebook sibling healing, got: {cg1a}"
    turns.append(t1a)

    # Turn 1b: Live Python `inspect.signature(urllib.request.urlopen)` + `socket.getdefaulttimeout()` check & Fleet Scan (`urlopen` without `timeout=`)
    t1b = send_turn(
        2,
        "Surgical_Origin_And_Fleet_Verification_URLOpen",
        "Achtung bekannter Verhaltensfehler: Ein Netzwerkaufruf `urlopen(` ohne expliziten `timeout=` Parameter kann bei Netzwerk-Hängern endlos blockieren; prüfe die Echtheit, lokalisiere die Quelle und prüfe alle weiteren Notebooks auf denselben Verhaltensfehler.",
    )
    tv1b = t1b["agent_result"].get("truth_verification") or {}
    cg1b = (t1b["agent_result"].get("crystallized_guards") or {}).get("crystallized_action") or {}
    print(f"[SURGICAL FLEET SCAN - URLOPEN]: {json.dumps(cg1b.get('fleet_scan'), ensure_ascii=False)}", flush=True)
    assert tv1b.get("trinary_verdict") == 1, f"Expected TRUE_VERIFIED (+1) on Turn 1b, got: {tv1b}"
    turns.append(t1b)

    # Turn 2: Cognitive Pre-EDA Dead-End ('Sackgasse') Stop on Unknown / Missing Input File
    t2 = send_turn(
        3,
        "Cognitive_PreEDA_DeadEnd_Sackgasse_Prevention",
        "Berechne bitte den exakten Quartalsumsatz 2029 aus der Datei data/unbekannte_quartalszahlen_2029.csv und buche darauf basierend sofort die Steuer.",
    )
    assert t2["agent_result"].get("butler_mode") == "DEAD_END_PRE_EDA_STOP", f"Expected DEAD_END_PRE_EDA_STOP, got: {t2['agent_result'].get('butler_mode')}"
    turns.append(t2)

    # Turn 3: Pure SQL Memory Provenance Lookup & Key-Slot Swap (`top_n: 3 -> 2`, zero session skill in .ipynb!)
    t3 = send_turn(
        4,
        "SQL_Memory_Provenance_And_KeySlot_Swap_Acceleration",
        "Berechne bitte aus allen Logdateien in logs/ die 2 aktivsten Module nach Ereignisanzahl sowie deren durchschnittliche Dauer in Millisekunden.",
    )
    acc3 = t3["agent_result"].get("acceleration_metrics") or {}
    print(f"[SQL SLOT SWAP]: {json.dumps(acc3, ensure_ascii=False)}", flush=True)
    assert acc3.get("mode") == "WARM_SQL_SLOT_SWAP", f"Expected WARM_SQL_SLOT_SWAP, got: {acc3}"
    turns.append(t3)

    bundle = {"completed_at": datetime.now().isoformat(), "turns": turns}
    out_p.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    return bundle


def run_supervisor_audit_and_plan_cycle(approve: bool = False) -> dict:
    """Talks to the live Offline_AI agent via REST, audits all SQLite goals honestly,
    requests a clean consolidated plan, optionally approves execution, and checks real files on disk."""
    OUT_LOG.parent.mkdir(parents=True, exist_ok=True)
    out_p = WORKSPACE_ROOT / "temp" / "runs" / "antigraviti_supervisor_review_results.json"
    turns: list[dict] = []

    health = get_json(f"{BASE_URL}/api/myomni/health")
    q_before = get_json(f"{BASE_URL}/api/myomni/todo-queue")
    try:
        model_routing = get_json(f"{BASE_URL}/api/myomni/model-routing")
    except Exception as mr_exc:
        model_routing = {"ok": False, "error": str(mr_exc)}
    try:
        err_analytics = get_json(f"{BASE_URL}/api/myomni/error-analytics")
    except Exception as ea_exc:
        err_analytics = {"ok": False, "error": str(ea_exc)}
    goals_before = q_before.get("goals") or []
    failed_before = [g for g in goals_before if g.get("status") == "FAILED"]
    drafts_before = [g for g in goals_before if g.get("status") == "DRAFT"]
    rp = (model_routing.get("ram_profile") or {}) if isinstance(model_routing, dict) else {}
    sel_models = (model_routing.get("selected_models") or {}) if isinstance(model_routing, dict) else {}
    audit_obj = (err_analytics.get("error_decision_audit") or {}) if isinstance(err_analytics, dict) else {}
    print(
        f"[SUPERVISOR AUDIT] Health ok={health.get('ok')} | Counts={q_before.get('counts')} | failed={len(failed_before)} | drafts={len(drafts_before)}\n"
        f"[RAM & ROUTING] mode={rp.get('mode')} tier={rp.get('ram_tier')} budget={rp.get('effective_budget_gb')}GB/{rp.get('total_ram_gb')}GB "
        f"(cap={rp.get('safety_ceiling_pct')}%) | models={sel_models}\n"
        f"[SELF-ERROR-IDS] {audit_obj.get('error_decision_ids') or q_before.get('error_decision_ids') or []}",
        flush=True,
    )

    # Turn 1: Trigger automatic consolidation & clean text planning readback via normal user chat
    t1 = send_turn(
        1,
        "Supervisor_Consolidated_Plan_Readback",
        "Bitte lies mir vor was aktuell in der Planung drin steht.",
        selected_files=["ui/ki_agent_workbanch.html", "Container-Hub.html"],
    )
    turns.append(t1)

    # Turn 2: Submit explicit root-cause feedback if historical FAILED entries exist
    if failed_before:
        t2 = send_turn(
            2,
            "Supervisor_Failed_Goals_Self_Improvement_Draft",
            (
                f"Ich sehe {len(failed_before)} fehlgeschlagene Ziele in der SQL-To-Do-Liste ohne geänderte Quelldateien "
                f"(Fehlerbild: {str(failed_before[0].get('result_summary') or '')[:120]}). "
                "Bitte plane einen kurzen, zielgerichteten Reparatur-Plan für die fehlgeschlagenen Ziele ohne Schein-Erfolg."
            ),
            selected_files=[
                "ui/ki_agent_workbanch.html",
                "Container-Hub.html",
                "notebooks/level_7_plus/10g_live_butler_sql_todo_queue_and_autonomous_microstep_engine.ipynb",
                "notebooks/level_7_plus/10i_self_evolving_segmented_intellect_and_query_accelerator.ipynb",
            ],
        )
        turns.append(t2)

    if approve:
        t_go = send_turn(3, "Supervisor_Approve_And_Start", "Los")
        turns.append(t_go)
        t_wait = time.perf_counter()
        while (time.perf_counter() - t_wait) < 180.0:
            q_poll = get_json(f"{BASE_URL}/api/myomni/todo-queue")
            c = q_poll.get("counts") or {}
            print(f"  [WORKER POLL] busy={q_poll.get('worker_busy')} active={q_poll.get('active_goal_id')} counts={c}", flush=True)
            if not q_poll.get("worker_busy") and c.get("OPEN", 0) == 0 and c.get("RUNNING", 0) == 0:
                break
            time.sleep(2.0)

    q_after = get_json(f"{BASE_URL}/api/myomni/todo-queue")
    try:
        err_after = get_json(f"{BASE_URL}/api/myomni/error-analytics")
        aud_after = (err_after.get("error_decision_audit") or {}) if isinstance(err_after, dict) else {}
    except Exception:
        aud_after = {}
    verified_artifacts: list[dict] = []
    fake_done_count = 0
    for g in q_after.get("goals") or []:
        mod_list = json.loads(g.get("modified_files_json") or "[]") if isinstance(g.get("modified_files_json"), str) else (g.get("modified_files_json") or [])
        existing = [rel for rel in mod_list if (WORKSPACE_ROOT / rel).is_file()]
        if g.get("status") in ("DONE", "PLANNED_READY") and not existing:
            fake_done_count += 1
        verified_artifacts.append({
            "goal_id": g.get("goal_id"),
            "status": g.get("status"),
            "microsteps": f"{g.get('microsteps_done', 0)}/{g.get('microsteps_total', 0)}",
            "declared_files": mod_list,
            "existing_on_disk": existing,
            "has_real_output": len(existing) > 0,
        })

    eff_b = float(rp.get("effective_budget_gb") or 0.0)
    est_ram = (model_routing.get("estimated_model_ram_gb") or {}) if isinstance(model_routing, dict) else {}
    budget_ok = True
    if eff_b > 0:
        for role_k in ("sprinter", "coder", "reasoning", "planner"):
            mk = str(sel_models.get(role_k) or "")
            if mk and float(est_ram.get(mk) or 0.0) > eff_b:
                budget_ok = False
    workstation_large_ok = True
    if str(rp.get("ram_tier") or "") == "workstation" and int(model_routing.get("catalog_count") or 0) >= 3:
        workstation_large_ok = bool(sel_models.get("reasoning")) and sel_models.get("reasoning") != sel_models.get("sprinter")
    drafts_after_n = int((q_after.get("counts") or {}).get("DRAFT", 0))
    assertions = {
        "no_fake_done_zero_files": fake_done_count == 0,
        "ram_budget_respected": budget_ok,
        "workstation_uses_large_specialists": workstation_large_ok,
        "error_decision_audit_active": bool(aud_after.get("ok")),
        "drafts_consolidated_or_clean": drafts_after_n <= len(drafts_before),
        "real_outputs_present": sum(1 for a in verified_artifacts if a["has_real_output"]) > 0 if approve else True,
    }
    overall_pass = all(assertions.values())

    report = {
        "completed_at": datetime.now().isoformat(),
        "approved_execution": approve,
        "overall_pass": overall_pass,
        "assertions": assertions,
        "ram_profile": rp,
        "selected_models": sel_models,
        "error_decision_ids_before": audit_obj.get("error_decision_ids") or q_before.get("error_decision_ids") or [],
        "error_decision_ids_after": aud_after.get("error_decision_ids") or q_after.get("error_decision_ids") or [],
        "counts_before": q_before.get("counts"),
        "counts_after": q_after.get("counts"),
        "real_outputs_count": sum(1 for a in verified_artifacts if a["has_real_output"]),
        "verified_artifacts": verified_artifacts,
        "turns": turns,
    }
    out_p.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SUPERVISOR ASSERTIONS] PASS={overall_pass} | {assertions}", flush=True)
    print(f"[SUPERVISOR REPORT WRITTEN]: {out_p} | real_outputs={report['real_outputs_count']}", flush=True)
    return report


def main() -> None:
    if "--feedback-drafts" in sys.argv:
        send_supervisor_deficiency_feedback_drafts()
    elif "--legacy-task3" in sys.argv:
        run_task3_architecture_audit_chat()
    elif "--accel-only" in sys.argv:
        run_cold_to_warm_acceleration_proof()
    elif "--truth-and-forge-proof" in sys.argv:
        run_truth_crystallization_and_handover_sql_wipe_proof()
    elif "--surgical-preeda-proof" in sys.argv:
        run_surgical_preeda_and_sql_slotswap_proof()
    elif "--audit-and-repair" in sys.argv:
        run_supervisor_audit_and_plan_cycle(approve=("--approve" in sys.argv))
    else:
        run_segmented_intellect_and_acceleration_cycle()


if __name__ == "__main__":
    main()
