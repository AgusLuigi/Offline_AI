# Harnes² vs. ai_agent_blueprint_runner - Logischer Vergleich

## 📊 ÜBERSICHT ÜBER BEIDE SYSTEME

| Aspekt | Harnes² ( neu ) | ai_agent_blueprint_runner ( exists ) |
|--------|----------------|-------------------------------------|
| **Zweck** | Notebook-verbesserndes System | Multi-Turn Multi-LLM Runner Manager |
| **Architektur** | Modul-Pipeline (12 Phasen) | Stochastischer Router + Planner |
| **Sprache** | Python | Python + async/await |
| **Versionierung** | SQLite-DB | SQLite-Routing-History |
| **Modelle** | Konfigurierbare Modelle | 7 LLM-Typen (fast_chat, reasoning, coding, logic) |
| **Schwergewichtigkeit** | Leichtgewicht | Umfangreiche ToolSuite |

---

## 🔄 GLEICHARTIGKEITEN

### 1. Multi-LLM Support
**Beide Systeme:**
- ✅ Unterstützen mehrere LLM-Modelle
- ✅ Fallback-Modelle bei Fehler
- ✅ Model-Auswahl basierend auf Aufgabentyp

**Harnes²:**
- Konfigurierbare Modelle (OLLAMA_MODEL_CODE_LOW, HIGH, LOGIC_LOW, HIGH, etc.)
- Modell-Eignungsbewertung in Phase 5 (Feedback)

**ai_agent_blueprint_runner:**
- 7 Modelle: `OLLAMA_MODEL_*` Konfiguration
- Query-rewriting mit `deepseek-r1`, `qwen3.8`, `qwen3:14b`
- `model_preference` fuer bestimmte Aufgaben

### 2. SQLite-Datenbank
**Beide Systeme:**
- ✅ Persistente Datenbank
- ✅ Routing-History Speicherung
- ✅ Session-Verwaltung

**Harnes²:**
```sql
CREATE TABLE sessions -- Session-Verwaltung
CREATE TABLE logs -- Logging aller Schritte
CREATE TABLE run_results -- Bewertungsergebnisse
CREATE TABLE versions -- Versionsverwaltung
CREATE TABLE feedback -- Feedback-Schleifen
```

**ai_agent_blueprint_runner:**
```sql
CREATE TABLE routing_history -- Routing Erfahrungen
```

### 3. Routing Entscheidungen
**Beide Systeme:**
- ✅ Anfrageanalyse vor der Verarbeitung
- ✅ Unterteilung in Fast-Path vs. komplex

**Harnes²:**
- Decision Tree Routing (HTML, Python, Legal, Text, History, Image)
- Mindestens 3 Quellen prüfen
- Fallback bei unklarem Intent

**ai_agent_blueprint_runner:**
- 3 Route-Modi: `DIRECT_FAST_PATH`, `WEB_RESEARCH`, `LOCAL_DATA_OR_CODE`
- Query rewriting für Multi-Turn Kontext
- Stochastische Intent-Erkennung

### 4. Schutzmechanismen
**Beide Systeme:**
- ✅ Sandbox-Umgebung
- ✅ Blocked Shell-Metazeichen
- ✅ Security-Prüfung

**Harnes²:**
- Backup-Schutz niemals überschreiben
- Unautorisierte Daten erkennen & blockieren
- Rekursionsschutz (max. 10 Versuche)

**ai_agent_blueprint_runner:**
- `BLOCKED_SHELL_METACHARS`: `;`, `&&`, `||`, `|`, `>`, `<`, etc.
- `DANGEROUS_CMD_PATTERNS`: `rm -rf`, `shutdown`, `diskpart`, etc.
- `safe_cli_argv` für sichere CLI-Ausführung

---

## 🔬 DIFFERENZEN

### 1. Architekturansatz

**Harnes²:**
```
PHASE 1: Start & Naming (Backup)
PHASE 2: Monitor (Augen/Arme)
PHASE 3: Decision Tree Routing
PHASE 4: Cleanup (Beine)
PHASE 5: Multi-Turn Feedback
PHASE 6: Diagnose & Optimierung
PHASE 7: CEO (Ziel setzen)
PHASE 8: CTO (Architektur)
PHASE 9: Programmer (Code)
PHASE 10: Reviewer (Qualität)
PHASE 11: Tester (SQLite-Iteration)
```

**ai_agent_blueprint_runner:**
```
1. Query Rewriting (Multi-Turn Context)
2. Stochastic Query Analysis
3. Dynamic Plan Creation
4. ReACT Execution (Tool → Thought → Action)
5. Qualification → Escalation → Fusion
6. Benchmark Evaluation
```

### 2. Rollen-Architektur

**Harnes²:**
- 4 spezialisierte Agenten (CEO, CTO, Programmer, Reviewer)
- Klare Trennung: Ziel → Architektur → Code → Quality
- Feedback-Schleife bei Qualitätsmangel

**ai_agent_blueprint_runner:**
- Keine festen "Rollen"
- Dynamische Model-Zuweisung
- Agent-Action mit `thought → tool_calls → done`

### 3. Tool-Suite

**Harnes² (11Phasen):**
- Web Search (via Decision Tree)
- HTML/Python/Legal/Text/Image Routing
- SQLite Logging & Versionierung
- **Keine festen Tool-Funktionen implementiert**

**ai_agent_blueprint_runner:**
- 15+ Tools definiert:
  - `web_search_ddg`, `web_fetch_page`
  - `system_health`, `list_ollama_models`
  - `list_installed_apps`, `export_excel`
  - `render_table_and_plot`
  - `write_file`, `edit_file`, `verify_code`
  - `run_cli`, `grep_search`, `list_files`
  - `read_file`, `done` (Sentinel)

### 4. Multi-Turn Conversation

**Harnes²:**
- Feedback-Schleifen über Nutzerreaktionen
- Kriterien-Anpassung basierend auf Lob/Korrektur
- **Keine explicit conversation memory Klasse**

**ai_agent_blueprint_runner:**
```python
class ConversationMemory:
    messages: List[ConversationTurn]
    rolling_summary: str
    max_recent_turns: int = 8
    
    def add_turn(...)
    def format_context(last_n=6)
```
- **Explizite ConversationMemory Klasse**
- Rolling Summary für langen Verlauf
- 8-turn window mit kompression

### 5. Evaluation & Benchmark

**Harnes²:**
- Ehrlichkeit, Genauigkeit, Passung, Security
- Qualifizierungsschwellen (70% Pass, 50% Rework)
- **Keine festen Benchmark-Evaluatoren**

**ai_agent_blueprint_runner:**
```python
class BenchmarkEvalSchema:
    relevance_pct, completeness_pct, utility_pct
    hallucination_risk_pct, critique, improvement_hint
```
- **6D-Benchmark-Evaluator** für Qualität
- Groundedness gegen Tool-Outputs
- NLI/Judge zur Qualifizierung

### 6. Code-Generation & Verify

**Harnes²:**
- Python Code-Generierung über Decision Tree
- **Keine explizite Code-Verifieierung implementiert**
- Syntaxprüfung fehlt noch

**ai_agent_blueprint_runner:**
```python
def tool_verify_code(path, run_tests=True):
    # AST parsing
    # py_compile
    # unittest execution
    # __main__ check
```
- **Comprehensive Code-Verifieierung**
- Syntaxprüfung durch AST + py_compile
- Unit-Test-Ausführung

### 7. Export & Visualisierung

**Harnes²:**
- **Keine Export-Funktionen implementiert**

**ai_agent_blueprint_runner:**
- Excel Export mit `export_excel`
- Plot-Visualisierung mit `render_table_and_plot`
- Formatierung via openpyxl
- Pandas DataFrame integration

---

## 🎯 STÄRKEN & SCHWÄCHEN

### Harnes² STÄRKEN
1. ✅ **Modularität** - Jede Phase ist unabhängig
2. ✅ **Decision Tree** - Klare Routing-Entscheidungen
3. ✅ **Rollen-Pipeline** - Klar strukturierte Verantwortlichkeiten
4. ✅ **Backupschutz** - Nie überschreiben von `_01.bak`
5. ✅ **Rekursionsschutz** - Max 10 Versuche
6. ✅ **SQLite-Dateibaum** - Volle Versionsverfolgung

### Harnes² SCHWÄCHEN
1. ❌ **Keine Multi-Turn Memory Implementation**
2. ❌ **Keine festen Tool-Funktionen** (nur Klassen gerahmt)
3. ❌ **Keine Code-Verifieierung**
4. ❌ **Keine Export/Visualisierung**
5. ❌ **Keine Benchmark-Evaluatoren**

### ai_agent_blueprint_runner STÄRKEN
1. ✅ **Komplette Tool-Suite** (15+ Tools)
2. ✅ **Multi-Turn ConversationMemory**
3. ✅ **Query Rewriting** für Kontext-Verständnis
4. ✅ **Benchmark Evaluators** (6D quality check)
5. ✅ **Code Verifieierung** (AST, py_compile, unittest)
6. ✅ **Export & Visualization** (Excel, PNG)

### ai_agent_blueprint_runner SCHWÄCHEN
1. ❌ **Keine festen Agenten-Rollen** (CEO, CTO, usw.)
2. ❌ **Kein Decision Tree Routing** (stochastisch statt strukturiert)
3. ❌ **Kein natürlicher Backupschutz**
4. ❌ **Kein expliziter Rekursionsschutz**
5. ❌ **Komplexere Architektur**

---

## 🔗 KOMBINATIONSMÖGLICHKEITEN

### Szenario 1: Harnes² mit Tool-Suite Erweiterung
**Füge hinzu:**
- `tool_web_search_ddg` aus blueprint
- `tool_system_health` aus blueprint
- `tool_export_excel` aus blueprint
- `tool_render_table_and_plot` aus blueprint
- `tool_verify_code` aus blueprint

### Szenario 2: Harnes² mit Multi-Turn Memory
**Füge hinzu:**
- `ConversationMemory` Klasse
- `rewrite_query_with_memory` Funktion
- `lookup_routing_memory` Integration

### Szenario 3: ai_agent_blueprint_runner mit Rollen-Pipeline
**Füge hinzu:**
- CEO → CTO → Programmer → Reviewer Pipeline
- Decision Tree Routing anstelle stochastisch
- Backup-Schutz & SQLite-Iteration

---

## 📝 FAZIT

| Kategorie | Harnes² | ai_agent_blueprint_runner | Empfehlung |
|-----------|---------|--------------------------|------------|
| **Architektur** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Harnes² klarer |
| **Tool-Suite** | ⭐ | ⭐⭐⭐⭐⭐ | Blueprint vollständiger |
| **Multi-Turn** | ⭐⭐ | ⭐⭐⭐⭐⭐ | Blueprint vollständiger |
| **Schutz** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Harnes² sicherer |
| **Evaluation** | ⭐⭐ | ⭐⭐⭐⭐⭐ | Blueprint vollständiger |

**Empfehlung:** Nutze Harnes² als Architektur-Überbau und integriere die Tool-Suite und Multi-Turn-Memory des ai_agent_blueprint_runner!

## 🔧 NÄCHSTE SCHritte FÜR HARNES²

1. ✅ Implementiere `ConversationMemory`
2. ✅ Füge Tool-Funktionen hinzu (Web Search, System Health, Export)
3. ✅ Implementiere `tool_verify_code`
4. ✅ Füge Benchmark-Evaluatoren hinzu
5. ✅ Integriere Query Rewriting für Multi-Turn Context

---

**Status:** Harnes² ist eine robuste, sichere Architektur - benötigt aber die praktischen Tool-Implementationen des Blueprint-Runners!
