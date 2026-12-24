# README - Harnes² Blueprint Library

## Übersicht

Dieses Verzeichnis enthält Blueprints und Architektur-Dokumentation für das **Harnes²** Konzept.

Harnes² ist ein **selbstverbesserndes Agenten-System für Jupyter-Notebooks**, das auf dem Decision Tree Konzept aus der Datei `Harness²_Rollen-Pipeline_Decision_Tree_&_Quellen.TXT` basiert.

## Architektur-übersicht

```
PHASE 1:  Start & Naming        - Backup (<NOTEBOOK_NAME>_01.bak), Session Init
PHASE 2:  Augen & Arme         - Monitoring & Logging
PHASE 3:  Decision Tree        - Routing (HTML/Python/Legal/Text/History/Image)
PHASE 4:  Abschluss & Aufräumen - Cleanup & Fixpoint Restore
PHASE 5:  Multi-Turn Feedback   - Ehrlichkeit, Genauigkeit, Security, Passung
PHASE 6:  Diagnose & Optimierung - Gap Analysis, Variants, Simulation
PHASE 7:  CEO                   - Ziel & Rahmen setzen
PHASE 8:  CTO                   - Architektur & Security
PHASE 9:  Programmierer         - Code & Implementation
PHASE 10: Reviewer              - Qualität & Kriterien-Check
PHASE 11: Tester & Rotation     - Tests & SQLite-Versionierung
```

## Schnellstart

```bash
# 1. Import the pipeline
from knowledge.release.library_agent.harness.harness_pipeline import HarnessPipeline

# 2. Initialize with your notebook
pipeline = HarnessPipeline("path/to/your/notebook.ipynb")

# 3. Run the pipeline
results = pipeline.run_pipeline("Meine Anfrage")
```

## Verzeichnisstruktur

```
knowledge/release/library_agent/harness/
├── block_mic.txt                     # Haupt-Übersicht
├── FULL_ARCHITECTURE.md             # Detailierte Architektur
├── FOLDER_STRUCTURE.txt             # Verzeichnis-Baum
├── README.md                        # Dieser Text
├── harness_pipeline.py              # Haupt-Orchestrator
├── modules/                         # Core-Module (Python)
│   ├── harness_start.py            # Phase 1
│   ├── harness_monitor.py          # Phase 2
│   ├── harness_routing.py          # Phase 3
│   ├── harness_cleanup.py          # Phase 4
│   ├── harness_feedback.py         # Phase 5
│   ├── harness_diagnose.py         # Phase 6
│   └── harness_tester.py           # Phase 11
├── agents/                          # Agenten-Rollen
│   ├── ceo_role.py                 # Phase 7
│   ├── cto_role.py                 # Phase 8
│   ├── programmer_role.py          # Phase 9
│   ├── reviewer_role.py            # Phase 10
│   └── README.md                   # Rollen-Dokumentation
├── pipelines/                       # Workflow-Definitionen
│   ├── decision_tree.yaml          # Decision Tree Config
│   ├── simple_review.yaml
│   ├── full_improvement.yaml
│   └── README.md
├── schemas/                         # Datenstrukturen
│   └── session_schema.sql          # SQLite Schema
└── tests/                           # Test-Suiten
    ├── test_start.py
    ├── test_monitor.py
    ├── test_routing.py
    └── test_rotation.py
```

## Integration mit Open-Source-Projekten

### OpenTracy (159 Stars)
- **Pattern**: propose → eval → approve → ship
- **Integration**: AHE autonomous loop, MCP Support

### ChatDev (34.9k Stars)
- **Pattern**: CEO/CTO/Programmierer/Reviewer-Rollen
- **Integration**: Workflow-basierte Orchestrierung

### multi-agent-code-review (9 Stars)
- **Pattern**: Orchestrator + Specialist Agents, fan-out/fan-in
- **Integration**: LangGraph-basierte Agent-Netzwerke

### AutoHarnes (1 Star)
- **Pattern**: grades every trial, diffs against known-good, blocks regressions
- **Integration**: Regression-Blockschutz

## Schutzregeln

1. **Backup-Schutz**: `<NOTEBOOK_NAME>_01.bak` wird niemals überschrieben
2. **User-Vorrang**: Nutzervorgaben haben Vorrang
3. **Daten-Schutz**: Unautorisierte Daten werden erkannt und geblockiert
4. **Rekursionsschutz**: Keine Endlosschleifen
5. **Fixpunkte**: 8-Punkt-Bewertung, Visualisierungen sind geschützt

## Quellen

- Original Decision Tree Datei
- AutoHarnes: pritampanda15/autoharness (GitHub)
- OpenTracy: OpenTracy/OpenTracy (GitHub)
- ChatDev: OpenBMB/ChatDev (GitHub)
- multi-agent-code-review: alanchn31/multi-agent-code-review (GitHub)

## Lizenz

Apache-2.0 (basierend auf ChatDev)
