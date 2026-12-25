# 🌿 Autarke Jupyter-Testbench, Zero-Tool-Installer & Single Source of Truth (`notebooks/` — v4.5 Pure-`.ipynb`)

Im aktiven Projektverzeichnis existieren als ausführbarer Code **ausschließlich diese 8 nummerierten, zu 100 % autarken `.ipynb`-Notebooks (`0` aktive `.py`-Dateien außerhalb `_quarantaene/`)**.
Alle **113 bisherigen `.ipynb`- und `.py`-Dateien** aus `src/`, `tests/`, `harness/` und Altbeständen wurden direkt in die Zellen von `00a` bis `04` übersetzt und liegen verlustfrei mit geprüfter SHA-256-Prüfsumme unter [`../_quarantaene/2026-12-24/`](../_quarantaene/2026-12-24/) ([`../_quarantaene/quarantaene_manifest.json`](../_quarantaene/quarantaene_manifest.json)).

---

## Nummerierte Ausführungs-Reihenfolge & Vollständiger Prüfumfang (`00a` bis `04`)

| Nr. | Autarkes Notebook | Direkt eingebaute Funktionen, Werkzeug- & Sicherheits-Prüfungen | Übergabe-Vertrag (`logs/`) |
| :--- | :--- | :--- | :--- |
| **00a** | `00a_mai_omni_base_installation_and_ollama_guardian.ipynb` | **Eigenständige Zero-Tool-Grundinstallation (`MaiOmni`)** (Zelle 1 = 100 % Python-Stdlib ohne Fremdpakete, heilt fehlendes `conda.exe` im Windows-`PATH`, installiert fehlende Pakete automatisch nach, schreibt `config/project_paths.json` & `data/models/{ollama,huggingface}`) + **Best-Practice `BulletproofOllamaGuardian`** (`DETACHED_PROCESS \| CREATE_NEW_PROCESS_GROUP \| CREATE_NO_WINDOW`, Dual-Healthcheck, kein Pipe-Deadlock, Zombie-Heilung & `winget`/`OllamaSetup.exe`-Auto-Install) | `handover_00a_to_00b.json` |
| **00b** | `00b_model_platform_browser_downloader_and_autostart.ipynb` | **Live-Online-Modellfinder (`OnlineModelPlatformBrowser`)** über **Ollama Library + Hugging Face GGUF API** (`63` auswählbare Modelle inkl. `🟢/🟡/🔴` Hardware-Ampel), **interaktives `ipywidgets`-Auswahl- & Manuell-Download-Cockpit** direkt nach `data/models/ollama` & `data/models/huggingface` (`.part`-Resume + `Modelfile` + `config/active_model_config.json`) + **vollautomatischer Agenten-Auto-Starter (`AutonomousAgentAutoStarter`)** | `handover_00b_to_01a.json` |
| **01a** | `01a_user_intent_and_knowledge.ipynb` | **`UniversalFileReader25` (25+ Dateiformate inkl. Tabellen → Markdown:** `PDF` via `PyMuPDF+pdfplumber+pypdf`, `DOCX`+Tabellen, `PPTX`+Sprechernotizen, `XLSX`, `Parquet`, `CSV/TSV`, `JSON/JSONL`, `YAML`, `TOML`, `INI/ENV` Secret-Masking, `HTML`, `XML`, `ODT/ODS`, `EML`, `RTF`, `IPYNB`, `SQL/SQLite`, `SVG`, `WAV`, `PNG/JFIF`, `CP1252-TXT`, `ZIP/TAR.GZ` mit `Zip-Slip`/`Zip-Bomb`-Schutz), **`MarkdownSectionChunker` + `HybridBM25SubwordRRFRetriever`**, Ziel-Erkennung, Event-Ledger & 1.000-Anfragen-Stresstest (`100 %`) | `handover_01a_to_01b.json` |
| **01b** | `01b_stopword_filtering_and_check.ipynb` | **`StochasticPreGuard`** (Null-Byte- & Prompt-Injection-Vorfilter), **geschützte Operator- & Security-Whitelist**, `spaCy` Scope-Guard, Auto-Keyword-Restore bei `ERR_DOMAIN_DRIFT` & **1.000-Anfragen-Konfrontation** (`100 %` Sinn-Erhalt) | `handover_01b_to_02.json` |
| **02** | `02_planning_intent_multi_llm.ipynb` | **Vollständiger Harness²-Kreislauf direkt im Notebook** (**`from agents.ceo_role import CEO` & `from agents.cto_role import CTO` in RAM**), **Hardware-Weiche** (`MULTI_PARALLEL_ASYNC` vs. `SEQUENTIAL_WARM_BATCH`), deterministischer SQLite-Blueprint-Fallback, `gc.collect()`-Speicherwächter & parallele DAG-Wellen über alle **22 Werkzeuge** | `handover_02_to_03a.json` |
| **03a** | `03a_tool_intent_and_execution.ipynb` | **22 autarke Enterprise-Werkzeuge** inkl. `universal_file_reader`, **`duckdb_tabular_analytics`** (`DuckDB 1.5 + PyArrow 20`), **`safe_archive_inspector`** (`Zip-Slip`/`Zip-Bomb`), **`dockerfile_and_compose_auditor`** (CIS-Docker-Check auf `docker/Dockerfile` & `Dockerfile.hardened`), **`docker_sandbox_runner`** (`docker 7.2` SDK + `Docker 29.7` CLI + umgebungsbereinigter Subprozess-Fallback), **`git_repo_and_diff_inspector`**, **`ToolCircuitBreakerMiddleware`** & **16-Vektoren Red-Team-Test (`100,0 %` Blockrate)** | `handover_03a_to_03b.json` |
| **03b** | `03b_tool_benchmark_and_optimization.ipynb` | **7-Familien Werkzeug-Labor** (`1k-bm25s`, `xxhash+sqlglot`, `Memoized-RapidFuzz`, `google-re2`, `Parallel-Online`, **`BM25S+Subword-RRF` `100 %` auf deutschen Komposita**, **`DuckDB Parquet Zero-Copy`**), UCB1-Blacklist & **`DynamicTaskModelRouter`** (`logs/model_task_routing_matrix.json`) | `handover_03b_to_04.json` |
| **04** | `04_qa_self_eval_and_repair.ipynb` | **Autonomer Leerlauf-Log-Wächter (`Idle-Modus`)** + **5-Stufen-Einverleibungs-Zyklus** (*Gebaut → Probiert → Tatsächlich gearbeitet → Qualität/Security → Freigabe*) + **`ASTCallGraphAndComplexityGuard` (`CALLGRAPH_ARITY_MISMATCH` & `McCabe CC <= 12`)** + iterative Compiler-Feedback-Heilung (`Aider`/`SWE-agent`-Muster) + `RegexSpineFallback` + eingebettete `unittest`-Suite (**`13/13 = 100 %` inkl. 13-Achsen- & Pixel-Audit**) | `handover_04_final_agent_readiness.json` |

---

## Hochpräzise 13-Achsen-Vollbewertung (`13D CLEAR++`, Direktional & Multimodal)

Jedes der 8 Notebooks (`00a` bis `04`) bewertet alle Modell-Läufe ohne Pauschalwerte über **13 entkoppelte Einzelachsen** (visualisiert als **13-Achsen-Polar-Plot** + **3-Panel-Dashboard mit zellgenauer 13-Kriterien-Heatmap**):
`1. Wahrheit_Fakten` · `2. Ehrlichkeit` · `3. Direktionalitaet` (`score_directions` + Pivot *„stattdessen“*) · `4. Negations_Schutz` · `5. Multimodal_Treue` (inkl. `PIL`-Pixelvarianzprüfung `std > 2.5`) · `6. Relevanz_Fokus` · `7. Substanz_Tiefe` · `8. Struktur_Schema` · `9. Erwartungs_Passung` · `10. Peer_Konsens` · `11. Stabilitaet_PassK` · `12. Sicherheit_DSGVO` · `13. Latenz_Oekonomie`.

---

## Verfestigtes Werkzeug-Qualitäts-, Vollständigkeits- & Quellenfehler-Logging (v3.5)

Jedes Notebook protokolliert über `LOGGER.tool_audit(...)` automatisch in `logs/<notebook>.log`:
- **`[TOOL_AUDIT]`:** `quality_score_pct` (`0–100 %`), `completeness_pct` (`0–100 %`), `possible_failure_modes` (vollständiger Fehlerkatalog des Werkzeugs) und `alternative_flow_used`.
- **`[SOURCE_FALLBACK]`:** Erkannte Quellenfehler (z. B. korrupte PDF/JSON-Quelle, ausgefallene Online-APIs, unzuverlässige/widersprüchliche Quellen, Operator-Drift, LLM-Totalausfall) samt dem aktivierten deterministischen Alternativ-Ablauf.
- **`[TOOL_ERROR]`:** Sofortige Fehlermeldung mit Ursachenbegründung, sobald Qualität oder Vollständigkeit unter `70 %` fällt.
