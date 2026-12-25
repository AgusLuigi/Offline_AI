# Offline_AI — Autarke Modulare Jupyter-Plattform (`00a` bis `06e`)

Vollständig konsolidierte, **100 % autarke Single-Source-of-Truth-Architektur** ausschließlich auf Basis nummerierter Jupyter Notebooks (`notebooks/`). Sämtliche Funktionen, Sicherheits-Guardrails, 30 Enterprise-Werkzeuge, der globale Informations-Bus (`GlobalBlueprintStateBus`), das persistente `<think>`-Auswertungs-Gedächtnis, der PandasAI-Auto-Cache-Purger, 16-Achsen-Bewertungen und statistischen A/B-Visualisierungen sind direkt in den `.ipynb`-Dateien eingebettet (**`0` externe `.py`-Abhängigkeiten, `0` Verbindungen zum Archivordner**).

## Verzeichnisstruktur

- `notebooks/` — 16 nummerierte, eigenständig ausführbare Notebooks:
  - **Basis-Setup & Modellverwaltung (`00a`–`00b`):**
    - `00a_mai_omni_base_installation_and_ollama_guardian.ipynb` — Zero-Tool `MaiOmni`-Installer, Hardware-Fingerprint (`PC-ID`/SIMD) & `BulletproofOllamaGuardian`
    - `00b_model_platform_browser_downloader_and_autostart.ipynb` — Online-Modellfinder (Ollama + HuggingFace GGUF), manueller Projektpfad-Downloader (`data/models/`) & Agenten-Auto-Starter
  - **Kern-Pipeline & Evaluations-Testbench (`01a`–`04`):**
    - `01a_user_intent_and_knowledge.ipynb` — 25+-Format-Leser, Ziel-/DoD-Extraktor, Idempotenz-Cache (`003..998`), Hybrid-RRF & 1.000-Anfragen-Benchmark
    - `01b_stopword_filtering_and_check.ipynb` — `StochasticPreGuard`, geschützte Operator-Whitelist & `spaCy`-Kompression
    - `02_planning_intent_multi_llm.ipynb` — Geschlossener Harness²-Kreislauf (`CEO`/`CTO`), `ComplexityTierStrategyBalancer` & Wellen-DAG
    - `03a_tool_intent_and_execution.ipynb` — 30 autarke Werkzeuge, 9-Domänen DSGVO-/Eindringsicherheits-Prüfwerkbank & 16-Vektoren Red-Team-Test
    - `03b_tool_benchmark_and_optimization.ipynb` — 8-Familien Werkzeug-Labor (`BM25S+RRF`, `DuckDB Parquet`, `PandasAI-CachePurge+ThinkLog`, `sqlglot`, `RE2`), `UCB1` & `DynamicTaskModelRouter`
    - `04_qa_self_eval_and_repair.ipynb` — Leerlauf-Log-Wächter, 5-Stufen-Wahrheitsbeweis (*Gebaut → Probiert → Tatsächlich gearbeitet → Qualität → Freigabe*) & 20 Master-Unit-Tests
  - **Manuelle Benutzer-Cockpits (`05a`–`05c`):**
    - `05a_manual_sqlite_and_xml_knowledge_studio.ipynb` — Manuelles SQLite-Routing-Baum- (`SAVE_RITE`, `.bak`, `FX_CHAIN`) & XML-Wissens-Studio
    - `05b_manual_docker_multiuser_and_webui_cockpit.ipynb` — Manuelles Docker-, Multi-User-Quota- (`500 MB`) & CSP-Web-UI-Cockpit
    - `05c_manual_interactive_ide_voice_repair_and_analytics_hub.ipynb` — 3-Spalten-IDE, Offline-Sprach-/Screen-Brücke, manuelle Code-Reparatur & `MarketValuationAnalyzer`
  - **Klassenbasierte `Bluprint LLM` Spezial-Suiten (`06a`–`06d`):**
    - `06a_blueprint_pre_eda_semantic_data_and_words.ipynb` — 8-Klassen Pre-EDA (14 semantische Spaltentypen, 20-Spalten-Qualitätsmatrix, 4 NLP-Mancos-Boards, `cl_*` Clean-Overlay & Global-Bus)
    - `06b_blueprint_pandas_ai_live_loader_viz_and_think_log.ipynb` — 9-Klassen SQLite-zu-`globals()` Live-Loader, `v_*` Visual-Views, persistentes `<think>`-Auswertungs-Gedächtnis & zwingender PandasAI-Cache-Purger
    - `06c_blueprint_geolocator_address_cascade_and_lor.ipynb` — 7-Klassen Geo-Centroid-, Berliner LOR-Bezirks-/Kiez-ID- & 5-Stufen-Adress-Reparatur-Kaskade
    - `06d_blueprint_code_mirror_support_triage_and_workbench.ipynb` — 7-Klassen `DeepSeekMirror` Kristall-Code-Übersetzer, lokaler 4-Sektionen-Support-Bot & eigenständige KI-Agent-Workbench HTML
    - `06e_blueprint_iq_moa_security_llm_and_nonblocking_workbench.ipynb` — Dedizierte Security-/Privacy-LLMs (`llama-guard3:1b` & `granite3-guardian:2b`), `qwen2.5:1.5b` Sprinter + `MoA`-Synthese, AST-Import-/ISO-25010-Heilung & unterbrechungsfreie Butler-Workbench HTML5
- `knowledge/` — Aktive Laufzeit-Datenbanken (`knowledge_agent_routing_tree.db` & `nltk/knowledge_base.xml`)
- `data/models/` — Projektspeicher für lokale `ollama/`- und `huggingface/`-Modelle (`.gguf` & `Modelfile`)
- `config/` — Aktive JSON-Systemkonfigurationen (`project_paths.json`, `active_model_config.json`, `docker_global.json`)
- `docker/` — Gehärtetes Produktions-Containerprofil (`Dockerfile.hardened` & `.dockerignore`)
- `logs/` — Automatische Notebook-Protokolle (`*.log`), Übergabeverträge (`handover_*.json`) & Visualisierungen (`plots/*.png`)
