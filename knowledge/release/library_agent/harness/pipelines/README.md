# Harnes² - Pipeline & Workflow Definitionen

## Übersicht

Dieses Verzeichnis enthält die Workflow-Definitionen für die verschiedenen Harnes²-Pipelines.

## Pipeline-Architektur

### Decision Tree (decision_tree.yaml)
Das Herzstück von Harnes² - lenkt Anfragen basierend auf Typ zu den richtigen Werkzeugen und Quellen.

```yaml
types:
  - html: Web-Suche
  - python: Code-Generierung/Analyse  
  - legal: Rechtliche Anfrage
  - text: Text-Analyse
  - history: Historische Recherche
  - image: Bild-Analyse

minimale_quellen: 3  # Mindestens 3 Quellen prüfen
```

### Simple Review Pipeline (simple_review.yaml)
Einfache Code-Review-Pipeline für schnelle Checks.

### Full Improvement Pipeline (full_improvement.yaml)
Vollständige Verbesserungspipeline mit allen 12 Phasen.

## Workflow-Fluss

```
User-Anfrage
    │
    ├─→ DecisionTreeRouting (decision_tree.yaml)
    │    ├─→ HTML → Web-Suche
    │    ├─→ Python → Code-Generierung
    │    ├─→ Legal → Rechtliche Quellen
    │    └─→ ...
    │
    ├─→ MultiTurnFeedback (Feedback-Schleife)
    │
    └─→ RollenPipeline (CEO → CTO → Programmierer → Reviewer)
```

## Integration in Notebooks

```python
from knowledge.release.library_agent.harness.pipelines.decision_tree import DecisionTreeRouter

router = DecisionTreeRouter("path/to/decision_tree.yaml")
result = router.route("meine_anfrage")
```

## Quellen

- Original Decision Tree Datei
- AutoHarnes, OpenTracy, ChatDev, multi-agent-code-review
