#!/usr/bin/env python3
"""Antigraviti Chat- & Anweisungs-Treiber für den Offline_AI Level-7+ Agenten.

Führt den vollständigen Dialog- und Ausführungszyklus über die echte HTTP-Schnittstelle
(`http://127.0.0.1:8765/api/myomni/orchestrate` & `/api/myomni/todo-queue` & `/api/myomni/tts-synthesize`):
1. Smalltalk ohne ### Markdown + Prüfung der hörbaren Offline-TTS-Synthese (`Microsoft Hedda Desktop`).
2. Übergabe aller 9 UI-, Audio- & Echo-Schutz-Ziele als SQL-Entwurf (`DRAFT`), ohne vorzeitig Dateien zu ändern.
3. Kurztext-Startfreigabe (`Ja, starte jetzt!`) -> `OPEN` -> Asynchrone Mikroschritt-Abarbeitung inkl. Online-/PyPI-Recherche.
4. Paralleler Smalltalk während Hintergrundarbeit & Warten auf `100 % DONE` + Leerlauf-Sprachmeldung.
"""
from __future__ import annotations

import json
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
            else ["Standby-Checkbox", "Change Directory", "Index", "TTS", "Echo-Schutz", "Overlay", "Esc-Taste", "localStorage"],
            "enabled_tools": ["audio_stt", "api_hook"],
        },
    }
    print(f"\n==================== RUNDE {turn_no}: {label} ====================", flush=True)
    print(f"[BENUTZER -> AGENT] ({datetime.now().strftime('%H:%M:%S')}): {prompt[:280]}{'...' if len(prompt) > 280 else ''}", flush=True)
    t0 = time.perf_counter()
    status_code, data = post_json(API_URL, payload, timeout=420.0)
    wall_s = round(time.perf_counter() - t0, 2)
    ans = str(data.get("response") or "")
    print(
        f"[AGENT -> BENUTZER] HTTP {status_code} in {wall_s}s | Modus={data.get('butler_mode') or 'NOTEBOOK_PIPELINE'} "
        f"| Notebooks={data.get('selected_notebooks')}",
        flush=True,
    )
    print(f"[ANTWORT]:\n{ans}\n", flush=True)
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
    """Additiv bewahrter Chat-Lauf aus Aufgabe 2 (UI, TTS, Echo-Schutz & Esc-Stopp)."""
    results: list[dict] = []
    t1 = send_turn(
        1,
        "Smalltalk_Und_TTS_Vorlese_Check",
        "Hallo Butler! Guten Abend, lass uns kurz testen, ob unser lockerer Smalltalk natürlich ohne ### Überschriften klingt und direkt über den TTS-Synthesizer hörbar vorgelesen werden kann.",
    )
    tts_code, tts_res = post_json(f"{BASE_URL}/api/myomni/tts-synthesize", {"text": t1["agent_result"].get("response", "")})
    t1["tts_check"] = {"http": tts_code, **tts_res}
    results.append(t1)
    return results


def run_task3_architecture_audit_chat() -> list[dict]:
    """Aufgabe 3 (KI-in-der-Loop): Übergibt den Architektur-Audit-, Bereinigungs- & Wissenserhalt-Auftrag per Chat an den lokalen Agenten."""
    OUT_LOG.parent.mkdir(parents=True, exist_ok=True)
    task3_log = WORKSPACE_ROOT / "temp" / "runs" / "antigraviti_task3_architecture_audit_chat.json"
    results: list[dict] = []
    audit_files = [
        "src/agent/level_7_plus/myomni_orchestrator.py",
        "src/agent/Antigraviti_talk_to_agent.py",
        "src/agent/level_7_plus/rademe.md",
    ]
    audit_keywords = [
        "Architektur-Audit",
        "Schlanker Orchestrator",
        "Level 7 Plus",
        "Jupyter Notebooks",
        "Umsortierung",
        "Wissenserhalt",
        "stochastisch",
        "AST-Prüfung",
        "neues ipynb",
        "council",
    ]

    # Runde 1: Kurzer Smalltalk-Check (ohne ###)
    t1 = send_turn(
        1,
        "Smalltalk_Bereitschaft_Check",
        "Hallo Butler! Bist du bereit für einen neuen Architektur-Audit-Auftrag für deinen Orchestrator unter src/?",
        selected_files=audit_files,
        keywords=audit_keywords,
    )
    results.append(t1)

    # Runde 2: Übergabe des vollständigen Architektur-Audit-Auftrags als SQL-Entwurf (DRAFT)
    audit_prompt = (
        "AUFTRAG: Architektur-Audit, Bereinigung & Wissens-Erhalt (SRC / My Omni Orchestrator)\n"
        "Erfasse diese Ziele zunächst sauber als Entwurf (DRAFT) in deiner SQL-To-Do-Liste, ohne sofort loszurennen:\n"
        "1. Prüfe stochastisch-dynamisch per Bewertung und AST (nicht hardcodiert!), ob src/agent/level_7_plus/myomni_orchestrator.py unzulässige Fach-/Produktlogik, aufgeblähte Heuristiken oder Langzeit-Planungslogik enthält, und lege alle Mängel (Datei, Funktion/Block, Grund der Fehlplatzierung, Zielpfad) über Bewertungs-Scores fest.\n"
        "2. Sortiere fehlplatzierte Fachlogik gezielt und additiv in die jeweils zuständigen Jupyter Notebooks unter notebooks/level_7_plus/ um; falls eine Richtung in kein bestehendes Notebook passt, baue eigenständig ein neues klar benanntes 6-Block-Jupyter-Notebook inklusive Statistiken und Metriken.\n"
        "3. Bewahre alles bestehende Wissen additiv (kein Löschen, kein Überschreiben von Zellen, Historien oder Benutzerdateien; erstelle bei Unsicherheit wie src/agent/Antigraviti_talk_to_agent.py einen Entwurf-Eintrag statt destruktiver Änderungen), entferne Ballast aus dem Orchestrator erst nach Verifikation im Ziel-Notebook und bestätige per AST-Prüfung und Nachbewertung, dass keine Daten verloren gingen."
    )
    t2 = send_turn(
        2,
        "Architektur_Audit_Auftrag_Als_SQL_Entwurf",
        audit_prompt,
        selected_files=audit_files,
        keywords=audit_keywords,
    )
    q_draft = get_json(f"{BASE_URL}/api/myomni/todo-queue")
    print(f"[SQL QUEUE NACH ENTWURF] Counts={q_draft.get('counts')}", flush=True)
    t2["queue_after_draft"] = q_draft.get("counts")
    results.append(t2)

    # Runde 3: Kurztext-Startfreigabe -> setzt DRAFT auf OPEN und startet Hintergrund-Worker
    t3 = send_turn(
        3,
        "Kurztext_Startfreigabe",
        "Ja, starte jetzt!",
        selected_files=audit_files,
        keywords=audit_keywords,
    )
    results.append(t3)

    time.sleep(0.6)
    # Runde 4: Paralleler Smalltalk während der Hintergrund-Worker arbeitet
    t4 = send_turn(
        4,
        "Paralleler_Status_Smalltalk",
        "Wie steht die Hintergrundarbeit gerade?",
        selected_files=audit_files,
        keywords=audit_keywords,
    )
    results.append(t4)

    # Warten bis der Hintergrund-Worker alle offenen Mikroschritte beendet hat
    t_wait = time.perf_counter()
    final_q = {}
    while (time.perf_counter() - t_wait) < 240.0:
        final_q = get_json(f"{BASE_URL}/api/myomni/todo-queue")
        c = final_q.get("counts") or {}
        print(f"  [WORKER POLL] busy={final_q.get('worker_busy')} active={final_q.get('active_goal_id')} counts={c}", flush=True)
        if not final_q.get("worker_busy") and c.get("OPEN", 0) == 0 and c.get("RUNNING", 0) == 0:
            break
        time.sleep(2.5)

    # Runde 5: Direkter Aufruf der dynamischen Notebook-Pipeline (force_pipeline=True) für den Audit-Bericht
    t5 = send_turn(
        5,
        "Dynamische_Notebook_Kette_Architektur_Audit_Bericht",
        (
            "Erstelle als Markdown-Bericht den vollständigen Architektur-Audit-Bericht für src/agent/level_7_plus/myomni_orchestrator.py "
            "und src/: Liste alle Verstöße (Datei, Funktion/Block, Grund der Fehlplatzierung), zeige den genauen Zielpfad "
            "(bestehendes Notebook unter notebooks/level_7_plus/ vs. neu anzulegendes Notebook), prüfe stochastisch alle Mängel "
            "und bestätige per AST-Check den additiven Wissenserhalt."
        ),
        selected_files=audit_files,
        keywords=audit_keywords,
        force_pipeline=True,
    )
    results.append(t5)

    results.append({"final_queue": final_q})
    OUT_LOG.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    task3_log.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n[ANTIGRAVITI TASK-3 CHAT-LAUF ABGESCHLOSSEN]", flush=True)
    return results


def send_supervisor_deficiency_feedback_drafts() -> dict:
    """KI-in-der-Loop Rückmeldung (Runde 6): Verankert die stochastisch ermittelten Mängel & Unsicherheits-Entwürfe als DRAFT in SQL."""
    feedback_prompt = (
        "KI-IN-DER-LOOP PRÜFBEFUND & MÄNGEL-RÜCKMELDUNG (bitte ausschließlich als Entwurf / DRAFT in agent_goal_todo_queue sichern, noch nicht starten):\n"
        "1. [MANGEL-1 / SCHEIN-DONE BEHEBEN] Ersetze im AsyncGoalMicroStepWorkerDaemon die hardcodierten if/elif-Weichen durch eine echte stochastisch-dynamische Ausführungs- und Nachbewertungsschleife über lokale Ollama-Modelle und Level-7-Plus-Notebooks, inklusive Vorher/Nachher-Ziel-Delta-Prüfung gegen Schein-Erfolge.\n"
        "2. [MANGEL-2 / ORCHESTRATOR ENTSCHLACKEN] Extrahiere die 14 stochastisch mit P(Mangel)>=0.56 bewerteten Fachlogik-Einheiten (6.093 LOC) additiv als Runtime-Zellen in ihre TF-IDF-zuständigen Level-7-Plus-Notebooks (00b, 00z, 01a, 06a, 10a, 10c, 10d, 10e, 10f, 10g, 10h) sowie ein neues Notebook 10i für Architektur-Audit & dynamisches Symbol-Loading, verifiziere vorab per AST und verschlanke erst danach myomni_orchestrator.py.\n"
        "3. [MANGEL-3 / PIPELINE-WIEDERHOLUNGSSCHLEIFE] Behebe in _synthesize_final_answer die 700-Zeichen-Dateitrunkierung durch AST-Struktur-Zusammenfassungen, setze repeat_penalty>=1.18 und prüfe auch Pipeline-Antworten über StochasticResponseAndErrorEvaluator.\n"
        "4. [UNSICHERHEITS-ENTWURF REGEL 5] Belasse die Benutzerdatei src/agent/Antigraviti_talk_to_agent.py unangetastet ohne Löschen (Trinary=0) und halte diesen Entwurf für eine optionale spätere Verschiebung nach tests/ bereit."
    )
    t6 = send_turn(
        6,
        "Supervisor_Maengel_Und_Unsicherheits_Entwuerfe_In_SQL",
        feedback_prompt,
        selected_files=[
            "src/agent/level_7_plus/myomni_orchestrator.py",
            "src/agent/Antigraviti_talk_to_agent.py",
        ],
        keywords=["Mängel-Rückmeldung", "Schein-Erfolg", "stochastisch", "DRAFT", "10i", "AST"],
        force_pipeline=False,
        is_retry_or_correction=True,
    )
    q_snap = get_json(f"{BASE_URL}/api/myomni/todo-queue")
    print(f"[SQL QUEUE NACH MÄNGEL-RÜCKMELDUNG] Counts={q_snap.get('counts')}", flush=True)
    t6["queue_after_feedback"] = q_snap.get("counts")
    fb_log = WORKSPACE_ROOT / "temp" / "runs" / "antigraviti_task3_supervisor_feedback.json"
    fb_log.write_text(json.dumps(t6, indent=2, ensure_ascii=False), encoding="utf-8")
    return t6


def main() -> None:
    import sys as _sys
    if "--feedback-drafts" in _sys.argv:
        send_supervisor_deficiency_feedback_drafts()
    else:
        run_task3_architecture_audit_chat()


if __name__ == "__main__":
    main()
