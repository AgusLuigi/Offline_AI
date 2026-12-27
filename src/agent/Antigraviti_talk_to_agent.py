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


def send_turn(turn_no: int, label: str, prompt: str) -> dict:
    payload = {
        "global_user_prompt": prompt,
        "user_language": "de",
        "execution_depth": "operational",
        "target_workspace": {
            "root_name": WORKSPACE_ROOT.name,
            "target_path": str(WORKSPACE_ROOT),
            "active_folder": "",
            "selected_files": ["Container-Hub.html", "ui/ki_agent_workbanch.html"],
        },
        "global_ui_project_terms": {
            "workbench_keywords": ["Standby-Checkbox", "Change Directory", "Index", "TTS", "Echo-Schutz", "Overlay", "Esc-Taste", "localStorage"],
            "enabled_tools": ["audio_stt", "api_hook"],
        },
    }
    print(f"\n==================== RUNDE {turn_no}: {label} ====================", flush=True)
    print(f"[BENUTZER -> AGENT] ({datetime.now().strftime('%H:%M:%S')}): {prompt[:240]}{'...' if len(prompt) > 240 else ''}", flush=True)
    t0 = time.perf_counter()
    status_code, data = post_json(API_URL, payload)
    wall_s = round(time.perf_counter() - t0, 2)
    ans = str(data.get("response") or "")
    print(f"[AGENT -> BENUTZER] HTTP {status_code} in {wall_s}s | Modus={data.get('butler_mode')}", flush=True)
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


def main() -> None:
    OUT_LOG.parent.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []

    # Runde 1: Smalltalk + Prüfung der hörbaren TTS-Synthese für die Smalltalk-Antwort
    t1 = send_turn(
        1,
        "Smalltalk_Und_TTS_Vorlese_Check",
        "Hallo Butler! Guten Abend, lass uns kurz testen, ob unser lockerer Smalltalk natürlich ohne ### Überschriften klingt und direkt über den TTS-Synthesizer hörbar vorgelesen werden kann.",
    )
    tts_code, tts_res = post_json(f"{BASE_URL}/api/myomni/tts-synthesize", {"text": t1["agent_result"].get("response", "")})
    print(f"[TTS-SYNTHESIZER CHECK] HTTP {tts_code} -> {tts_res}", flush=True)
    t1["tts_check"] = tts_res
    results.append(t1)

    # Runde 2: Nachbesserungs-Ziel (Zyklus 2) als SQL-Entwurf (DRAFT) erfassen
    t2 = send_turn(
        2,
        "Nachbesserung_Zyklus2_Als_SQL_Entwurf_Erfassen",
        (
            "Bitte erfasse dieses Nachbesserungs-Ziel zuerst als Entwurf (DRAFT) in deiner 00z SQL-To-Do-Tabelle, ohne sofort Dateien zu ändern:\n"
            "1. Aktualisiere in ui/ki_agent_workbanch.html den TTS-Synthesizer-Filter gegen Lade-Platzhalter (⏳ / isCurrentlyThinking), bewahre das Wellen-Mikrofon beim parallelen Senden per Enter/Button und verifiziere Echo-Schutz, Zoom-Overlay, Esc-Taste und localStorage."
        ),
    )
    q_draft = get_json(f"{BASE_URL}/api/myomni/todo-queue")
    print(f"[SQL QUEUE NACH ENTWURF] Counts={q_draft.get('counts')}", flush=True)
    assert q_draft["counts"].get("DRAFT", 0) >= 1, f"Erwartete >= 1 DRAFT-Ziel, erhielt: {q_draft.get('counts')}"
    t2["queue_after_draft"] = q_draft["counts"]
    results.append(t2)

    # Runde 3: Kurze Text-Startfreigabe
    t3 = send_turn(3, "Kurztext_Startfreigabe", "Ja, ok – starte jetzt!")
    results.append(t3)

    time.sleep(0.5)
    # Runde 4: Paralleler nicht-blockierender Smalltalk während die Mikroschritte im Hintergrund laufen
    t4 = send_turn(4, "Paralleler_Smalltalk_Waehrend_Hintergrundarbeit", "Wie läuft die Arbeit im Hintergrund gerade?")
    results.append(t4)

    # Warten bis alle offenen Mikroschritte vollständig abgearbeitet sind
    t_wait = time.perf_counter()
    final_q = {}
    while (time.perf_counter() - t_wait) < 180.0:
        final_q = get_json(f"{BASE_URL}/api/myomni/todo-queue")
        c = final_q.get("counts") or {}
        print(f"  [WORKER POLL] busy={final_q.get('worker_busy')} active={final_q.get('active_goal_id')} counts={c}", flush=True)
        if not final_q.get("worker_busy") and c.get("OPEN", 0) == 0 and c.get("RUNNING", 0) == 0:
            break
        time.sleep(2.0)

    results.append({"final_queue": final_q})
    OUT_LOG.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n[ANTIGRAVITI DIALOG- & MIKROSCHRITT-LAUF ABGESCHLOSSEN]", flush=True)


if __name__ == "__main__":
    main()
