# 🌿 Modulare Jupyter-Testbench & Single Source of Truth (`notebooks/`)

Dieser Ordner enthält die konsolidierte, verlustfrei aufgebaute **6-stufige Evaluations- und Mustercode-Pipeline** für `Offline_AI (MaiOmni)`. Alle abgelösten Alt-Notebooks liegen unverändert unter [`../_quarantaene/2026-12-24/notebooks/`](../_quarantaene/2026-12-24/notebooks/) und sind in [`../_quarantaene/quarantaene_manifest.json`](../_quarantaene/quarantaene_manifest.json) dokumentiert.

## Nummerierte Ausführungs-Reihenfolge

| Nr. | Notebook | Schwerpunkt | Übergabe-Vertrag (`logs/`) |
| :--- | :--- | :--- | :--- |
| **01a** | `01a_user_intent_and_knowledge.ipynb` | Deterministischer Wissensscan (`knowledge/` + `data/`), `bm25s` + `rapidfuzz` + SQLite FTS5 & Harness²-Eignungsprüfung | `handover_01a_to_01b.json` |
| **01b** | `01b_stopword_filtering_and_check.ipynb` | Kontext-sensitives Stopword-Filtering mit geschützter Operator-Whitelist (`spaCy` Scope-Guard) & 3-stufigem Vorher/Nachher-Korrelationscheck | `handover_01b_to_02.json` |
| **02** | `02_planning_intent_multi_llm.ipynb` | Multi-LLM DAG-Planung (Ollama Constrained JSON), `TopologicalSorter`/`networkx`-Prüfung & Schärfung via Harness² CEO/CTO + Chef-Architekt | `handover_02_to_03a.json` |
| **03a** | `03a_tool_intent_and_execution.ipynb` | Werkzeug-Kapselung mit `ToolExecutionEnvelope`, `sqlglot` AST-Taboo-Firewall, `FileGuard`, `google-re2` Secret-Filter & Docker-Bridge | `handover_03a_to_03b.json` |
| **03b** | `03b_tool_benchmark_and_optimization.ipynb` | Werkzeug-Labor (Altbestand vs. Open-Source v1 vs. Self-Optimized v2 mit `xxhash`-LRU) & adaptiver UCB1-Bandit-Router | `handover_03b_to_04.json` |
| **04** | `04_qa_self_eval_and_repair.ipynb` | `_01.bak`-Schutz, SQLite-10-Versionen-Rotation, `ruff` + `hypothesis`-Fuzzing, `libcst`/`Vertebra` Mikro-Chirurgie & Repo-Regressionsgate | `handover_04_final_agent_readiness.json` |

## Verbindliche 6-Block-Struktur jedes Notebooks
1. **Block 1:** Zentrale Konfiguration (SSOT) & automatischer Logger-Hook (`logs/<notebook>.log`)
2. **Block 2:** Wissens- & Audit-Zelle (Ursprungsdateien, SQL-Tabellen, Docs & SHA-256-Quarantäne-Prüfung)
3. **Block 3:** Logische Pipeline-Zellen (`[STEP 1]` bis `[STEP 4]`)
4. **Block 4:** Stochastisch-vs.-Deterministisch-Audit
5. **Block 5:** Modell-Wettbewerb (≥ 3 Läufe/Modell) & A/B-Evaluierung inkl. Polar-Radar & Dashboard-Plots
6. **Block 6:** Validierter JSON/Dict-Übergabe-Vertrag für das Folge-Notebook
