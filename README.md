# Offline_AI — Autarke Modulare Jupyter-Plattform (`00a` bis `05c`)

Vollständig konsolidierte, **100 % autarke Single-Source-of-Truth-Architektur** ausschließlich auf Basis nummerierter Jupyter Notebooks (`notebooks/`). Sämtliche Funktionen, Sicherheits-Guardrails, 25 Enterprise-Werkzeuge, 16-Achsen-Bewertungen und statistischen A/B-Visualisierungen sind direkt in den `.ipynb`-Dateien eingebettet (**`0` externe `.py`-Abhängigkeiten, `0` Verbindungen zum Archivordner**).

## Verzeichnisstruktur

- `notebooks/` — 11 nummerierte, eigenständig ausführbare Notebooks:
  - **Basis-Setup & Modellverwaltung (`00a`–`00b`):**
    - `00a_mai_omni_base_installation_and_ollama_guardian.ipynb` — Zero-Tool `MaiOmni`-Installer, Hardware-Fingerprint (`PC-ID`/SIMD) & `BulletproofOllamaGuardian`
    - `00b_model_platform_browser_downloader_and_autostart.ipynb` — Online-Modellfinder (Ollama + HuggingFace GGUF), manueller Projektpfad-Downloader (`data/models/`) & Agenten-Auto-Starter
  - **Kern-Pipeline & Evaluations-Testbench (`01a`–`04`):**
    - `01a_user_intent_and_knowledge.ipynb` — 25+-Format-Leser, Ziel-/DoD-Extraktor, Idempotenz-Cache (`003..998`), Hybrid-RRF & 1.000-Anfragen-Benchmark
    - `01b_stopword_filtering_and_check.ipynb` — `StochasticPreGuard`, geschützte Operator-Whitelist & `spaCy`-Kompression
    - `02_planning_intent_multi_llm.ipynb` — Geschlossener Harness²-Kreislauf (`CEO`/`CTO`), `ComplexityTierStrategyBalancer` & Wellen-DAG
    - `03a_tool_intent_and_execution.ipynb` — 25 autarke Werkzeuge, 9-Domänen DSGVO-/Eindringsicherheits-Prüfwerkbank & 16-Vektoren Red-Team-Test
    - `03b_tool_benchmark_and_optimization.ipynb` — 7-Familien Werkzeug-Labor (`BM25S+RRF`, `DuckDB Parquet`, `sqlglot`, `RE2`), `UCB1` & `DynamicTaskModelRouter`
    - `04_qa_self_eval_and_repair.ipynb` — Leerlauf-Log-Wächter, 5-Stufen-Wahrheitsbeweis (*Gebaut → Probiert → Tatsächlich gearbeitet → Qualität → Freigabe*) & 16 Master-Unit-Tests
  - **Manuelle Benutzer-Cockpits (`05a`–`05c`):**
    - `05a_manual_sqlite_and_xml_knowledge_studio.ipynb` — Manuelles SQLite-Routing-Baum- (`SAVE_RITE`, `.bak`, `FX_CHAIN`) & XML-Wissens-Studio
    - `05b_manual_docker_multiuser_and_webui_cockpit.ipynb` — Manuelles Docker-, Multi-User-Quota- (`500 MB`) & CSP-Web-UI-Cockpit
    - `05c_manual_interactive_ide_voice_repair_and_analytics_hub.ipynb` — 3-Spalten-IDE, Offline-Sprach-/Screen-Brücke, manuelle Code-Reparatur & `MarketValuationAnalyzer`
- `knowledge/` — Aktive Laufzeit-Datenbanken (`knowledge_agent_routing_tree.db` & `nltk/knowledge_base.xml`)
- `data/models/` — Projektspeicher für lokale `ollama/`- und `huggingface/`-Modelle (`.gguf` & `Modelfile`)
- `config/` — Aktive JSON-Systemkonfigurationen (`project_paths.json`, `active_model_config.json`, `docker_global.json`)
- `docker/` — Gehärtetes Produktions-Containerprofil (`Dockerfile.hardened` & `.dockerignore`)
- `logs/` — Automatische Notebook-Protokolle (`*.log`), Übergabeverträge (`handover_*.json`) & Visualisierungen (`plots/*.png`)
