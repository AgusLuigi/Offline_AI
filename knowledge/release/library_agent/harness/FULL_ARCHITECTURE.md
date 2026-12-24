# Harnes² - Complete Architecture Overview
# Version: 1.0
# Datum: 04.12.2026

================================================================================
                        HARNES² - ARCHITEKTUR ÜBERSICHT
================================================================================

KERNKONZEPT:
Ein Notebook-basierter Agent, der sich selbst verbessert durch:
- Decision Tree Routing
- Multi-Agenten Rollen (CEO, CTO, Programmierer, Reviewer)
- SQLite-basierte Versionsverwaltung
- Multi-Turn-Feedback-Schleifen
- Rekursionsschutz (keine Endlosschleifen)

================================================================================
                              ARKITEKTUR-SCHICHTEN
================================================================================

┌─────────────────────────────────────────────────────────────────────────────┐
│                         PHASE 1: START & NAMING                            │
│                      (harness_start.py)                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │  1. Notebook Name Erkennung                                           │  │
│  │  2. Backup Erstellung (<NOTEBOOK_NAME>_01.bak)                       │  │
│  │  3. Session Verzeichnis Initialisierung                               │  │
│  │  4. SQLite Datenbank Setup                                            │  │
│  │  5. Log-Ordner Erstellung                                             │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│  SCHUTZREGEL: Backup wird niemals überschrieben/gelöscht                   │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                        PHASE 2: ÜBERWACHUNG & LOGGING                      │
│                       (harness_monitor.py)                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │  A. Augen (Observation Points)                                        │  │
│  │     - data_input: Input-Daten Empfang                                 │  │
│  │     - data_output: Output Generierung                                 │  │
│  │     - error_capture: Fehlererkennung                                  │  │
│  │     - fallback_trigger: Fallback Aktivierung                          │  │
│  │     - skip_trigger: Skip-Bedingung                                    │  │
│  │                                                                         │  │
│  │  B. Arme (Memory Channels)                                            │  │
│  │     - read_memory: Lesekanal                                          │  │
│  │     - write_memory: Schreibkanal                                      │  │
│  │                                                                         │  │
│  │  C. Logging Protokoll                                                 │  │
│  │     - JSON-Datei Logs                                                 │  │
│  │     - SQLite Datenbank                                                │  │
│  │     - Blocked Data Log                                                │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│  SCHUTZREGEL: Unautorisierte Daten werden erkannt und geblockt             │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                   PHASE 3: DECISION TREE & QUELLEN-ROUTING                 │
│                      (harness_routing.py)                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────────────────────────────┐ │
│ │  ANFRAGE-TYPEN ROUTING:                                               │ │
│  │                                                                         │ │
│  │  HTML ──────────────────────→ Web-Suche (2 Tiefe)                     │ │
│  │  PYTHON ────────────────────→ Code-Generierung/Analyse (3 Tiefe)      │ │
│  │  GESCHETZLICHE ANFRAGE ────→ Rechtliche Quellen (3 Tiefe)             │ │
│  │  TEXT ──────────────────────→ Text-Analyse (2 Tiefe)                  │ │
│  │  ZEITGESCHICHTE ────────────→ Historische Recherche (3 Tiefe)         │ │
│  │  IMAGE ─────────────────────→ Bild-Analyse (2 Tiefe)                  │ │
│  └─────────────────────────────────────────────────────────────────────────┘ │
│  REGEL: Mindestens 3 Quellen prüfen                                      │
│  Fallback: Bei unklarem Intent → Standard-Text-Routing                   │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                   PHASE 4: AUSSTUFG & AUFRÄUMEN (BEINE)                    │
│                     (harness_cleanup.py)                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │  1. Log-Auswertung                                                   │  │
│  │  2. Output-Analyse                                                   │  │
│  │  3. Visualisierungs-Prüfung                                          │  │
│  │  4. Dialog-Zusammenfassung                                           │  │
│  │  5. Temporäre Augen/Beine entfernen                                  │  │
│  │  6. Nicht-Harness-Blöcke wiederherstellen                            │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
│  SCHUTZREGEL: Ohne Verbesserungsbedarf → Notebook unverändert            │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                     PHASE 5: MULTI-TURN-FEEDBACK                           │
│                      (harness_feedback.py)                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │  Bewertungskriterien:                                                 │  │
│  │     - Ehrlichkeit des Agenten                                         │  │
│  │     - Genauigkeit der Ergebnisse                                      │  │
│  │     - Passung zur Nutzeranfrage                                       │  │
│  │     - Security/Leak-Schutz                                            │  │
│  │     - Modell-Eignung                                                  │  │
│  │                                                                         │  │
│  │  Feedback-Schleife:                                                   │  │
│  │     - Lob/Correktur/Negative Nutzerreaktionen                         │  │
│  │     - Kriterienkalibrierung (Gewichte/Schwellen)                     │  │
│  │     - Neue Kriterien ergänzen (Blindflecken)                          │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                   PHASE 6: DIAGNOSE & OPTIMIERUNG                          │
│                      (harness_diagnose.py)                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │  Diagnose-Verfahren:                                                  │  │
│  │     1. Ziel/Ist-Vergleich                                             │  │
│  │     2. Konkrete Fehlstellen identifizieren                            │  │
│  │     3. Gezielte Varianten testen                                      │  │
│  │     4. Simulationen zur Verbesserung                                  │  │
│  │                                                                         │  │
│  │  SCHUTZREGEL:                                                         │  │
│  │     - Keine Rekursion der Harness in Optimierungsschleifen            │  │
│  │     - Keine Endlosschleifen und Selbst-Überholung                     │  │
│  │     - Geschützte Fixpunkte (8-Punkt-Bewertung, Visualisierungen)     │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                        AGENTEN-ROLLEN PIPELINE                             │
├─────────────────────────────────────────────────────────────────────────────┐
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │  CEO (Ziel & Rahmen)                                                  │  │
│  │     ↓ Diagnose übernimmt, Zielrichtung setzt                          │  │
│  │                                                                         │  │
│  │  CTO (Architektur & Security)                                         │  │
│  │     ↓ Technischen Zuschnitt definiert                                 │  │
│  │                                                                         │  │
│  │  Programmierer (Code & Implementation)                                │  │
│  │     ↓ Verbesserungen umsetzt                                          │  │
│  │                                                                         │  │
│  │  Reviewer (Qualität & Check)                                          │  │
│  │     ↓ Logik prüft, bei Mangel → Feedback-Schleife                    │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                    PHASE 11: TESTER & SQLITE-ROTATION                     │
│                     (harness_tester.py)                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │  TESTER-GATE:                                                         │  │
│  │     - Tests ausführen                                                 │  │
│  │     - Qualität vergleichen (mindestens gleich/besser)                 │  │
│  │     - bei Regression: verwerfen/zurücksetzen                          │  │
│  │                                                                         │  │
│  │  SQLITE ROTATION:                                                     │  │
│  │     - Versionen verwalten                                             │  │
│  │     - ab 10 Versionen: älteste/schlechteste rotieren                  │  │
│  │     - aktueller Stand + Backup immer geschützt                        │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘

================================================================================
                              VERBINDUNG ZU EXISTIERENDEN PROJEKTEN
================================================================================

┌─────────────────────────────────────────────────────────────────────────────┐
│  OpenTracy (159 Stars)                                                     │
│  "Self-improving AI agent harness"                                         │
│  Pattern: propose → eval → approve → ship                                  │
│  Integration: AHE autonomous loop, MCP Support                             │
├─────────────────────────────────────────────────────────────────────────────┤
│  ChatDev (34.9k Stars)                                                     │
│  "Multi-Agent Collaboration"                                               │
│  Pattern: CEO/CTO/Programmierer/Reviewer-Rollen                            │
│  Integration: Workflow-basierte Orchestrierung, YAML                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  multi-agent-code-review (9 Stars)                                         │
│  "Specialized Agents"                                                      │
│  Pattern: Orchestrator + Specialist Agents, fan-out/fan-in                 │
│  Integration: LangGraph-basierte Agent-Netzwerke                          │
├─────────────────────────────────────────────────────────────────────────────┤
│  AutoHarnes (1 Star)                                                       │
│  "Evaluation loop for agent harnesses"                                     │
│  Pattern: grades every trial, diffs against known-good, blocks regressions │
│  Integration: Regression-Blockschutz                                       │
└─────────────────────────────────────────────────────────────────────────────┘

================================================================================
                              DATEISTRUKTUR
================================================================================

knowledge/release/library_agent/harness/
├── block_mic.txt               # Haupt-Übersicht (diese Datei)
├── FULL_ARCHITECTURE.md        # Detailierte Architektur-Dokumentation
├── FOLDER_STRUCTURE.txt        # Verzeichnis-Baum
├── README.md                   # Setup & Quickstart Guide
├── modules/                    # Core-Module (Python)
│   ├── harness_start.py       # Phase 1: Backup & Session
│   ├── harness_monitor.py     # Phase 2: Augen/Arme & Logging
│   ├── harness_routing.py     # Phase 3: Decision Tree & Routing
│   ├── harness_cleanup.py     # Phase 4: Abschluss & Aufräumen
│   ├── harness_feedback.py    # Phase 5: Multi-Turn-Feedback
│   ├── harness_diagnose.py    # Phase 6: Diagnose & Optimierung
│   └── harness_tester.py      # Phase 11: Tests & SQLite-Rotation
├── agents/                     # Spezialisierte Rollen
│   ├── ceo_role.py           # Phase 7: Ziel & Rahmen
│   ├── cto_role.py           # Phase 8: Architektur & Security
│   ├── programmer_role.py    # Phase 9: Code & Implementation
│   ├── reviewer_role.py      # Phase 10: Qualität & Check
│   └── README.md             # Rollen-Dokumentation
├── pipelines/                  # Workflow-Definitionen
│   ├── decision_tree.yaml    # Decision Tree & Routing Konfiguration
│   ├── simple_review.yaml    # Einfache Code-Review-Pipeline
│   ├── full_improvement.yaml # Volle Verbesserungspipeline
│   └── README.md             # Pipeline-Dokumentation
├── schemas/                    # Datenstruktur-Definitionen
│   └── session_schema.sql    # SQLite Schema
└── tests/                      # Test-Suiten
    ├── test_start.py
    ├── test_monitor.py
    ├── test_routing.py
    └── test_rotation.py

================================================================================
                              IMPLEMENTIERUNGSPLAN
================================================================================

PHASE 1 (Basis) - IN ARBEIT:
[✓] block_mic.txt - Hauptübersicht erstellt
[✓] FOLDER_STRUCTURE.txt - Verzeichnisstruktur definiert
[✓] modules/harness_start.py - Phase 1 Implementierung
[✓] modules/harness_monitor.py - Phase 2 Implementierung
[✓] schemas/session_schema.sql - SQLite Schema
[ ] modules/harness_routing.py - Phase 3 Implementierung
[ ] modules/harness_cleanup.py - Phase 4 Implementierung
[ ] modules/harness_feedback.py - Phase 5 Implementierung
[ ] modules/harness_diagnose.py - Phase 6 Implementierung

PHASE 2 (Rollen):
[ ] agents/ceo_role.py - Phase 7
[ ] agents/cto_role.py - Phase 8
[ ] agents/programmer_role.py - Phase 9
[ ] agents/reviewer_role.py - Phase 10

PHASE 3 (Pipeline):
[ ] modules/harness_tester.py - Phase 11
[ ] pipelines/decision_tree.yaml - Decision Tree
[ ] pipelines/simple_review.yaml - Einfache Pipeline
[ ] pipelines/full_improvement.yaml - Volle Pipeline

PHASE 4 (Tests):
[ ] tests/test_start.py
[ ] tests/test_monitor.py
[ ] tests/test_routing.py
[ ] tests/test_rotation.py

================================================================================
                              SCHUTZREGELN
================================================================================

1. BACKUP-SCHUTZ: <NOTEBOOK_NAME>_01.bak wird niemals überschrieben
2. USER-VORRANG: Nutzervorgaben haben stets Vorrang vor Automatisierung
3. DATEN-SCHUTZ: Unautorisierte Daten werden erkannt und geblockiert
4. REKURSIONSSCHUTZ: Keine Endlosschleifen in Optimierungsschleifen
5. FALLBACK: Bei unklarem Intent wird Sicherheits-Standard angewendet
6. WIDERSPRUCHSMELDUNG: Widersprüchliche Quellen werden sichtbar markiert
7. ZEITLICHE BEGRENZUNG: Schleifen haben maximale Laufzeit

================================================================================
                           ZUSAMMENFASSUNG
================================================================================

Harnes² ist ein **Selbstverbesserungssystem** für Jupyter-Notebooks, das folgende
Features bietet:

✓ Decision Tree Routing für verschiedene Anfragetypen
✓ Multi-Agenten Rollen-Pipeline (CEO, CTO, Programmierer, Reviewer)
✓ SQLite-basierte Versionsverwaltung mit automatischer Rotation
✓ Multi-Turn-Feedback-Schleifen zur kontinuierlichen Verbesserung
✓ Rekursionsschutz und Schutzfixpunkte
✓ Integration bestehender Tools (AutoHarnes, OpenTracy, ChatDev, multi-agent-code-review)

Das System ist **modular aufgebaut** und kann schrittweise implementiert werden.
Alle Module sind als Python-Klassen mit klaren Verantwortlichkeiten konzipiert.

================================================================================

QUELLEN:
- Original Decision Tree Datei
- AutoHarnes: pritampanda15/autoharness (GitHub)
- OpenTracy: OpenTracy/OpenTracy (GitHub)
- ChatDev: OpenBMB/ChatDev (GitHub)
- Multi-Agent-Code-Review: alanchn31/multi-agent-code-review (GitHub)
- HuggingFace Agentic Evals: huggingface/papers/2610.14118
