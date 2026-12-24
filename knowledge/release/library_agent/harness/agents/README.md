# Harnes² - Agenten Rollen spezifiziert

## Übersicht

Dieses Verzeichnis enthält die Implementierung der spezialisierten Agenten-Rollen.

## Rollen-Pipeline

### Phase 7: CEO (Ziel & Rahmen)
**Datei:** `ceo_role.py`

**Verantwortung:**
- Diagnose vom Harness übernehmen
- Zielrichtung & Prioritäten setzen
- Nutzeranfrage & Fixpunkte im Fokus halten
- Zielverwässerung verhindern

**Pattern:** Top-down Steuerung, strategische Ausrichtung

---

### Phase 8: CTO (Architektur & Security)
**Datei:** `cto_role.py`

**Verantwortung:**
- Technischen Zuschnitt definieren
- Schnittstellen festlegen
- Security/Schutz prüfen
- Modell/Tool-Einsatz optimieren

**Pattern:** Technische Architektur, Sicherheits-Gate

---

### Phase 9: Programmierer (Code & Implementation)
**Datei:** `programmer_role.py`

**Verantwortung:**
- Verbesserungen umsetzen
- Fixpunkte schützen
- Änderungen nachvollziehbar halten

**Pattern:** Code-Update, Revisions-sicher

---

### Phase 10: Reviewer (Qualität & Check)
**Datei:** `reviewer_role.py`

**Verantwortung:**
- Logik prüfen
- Kriterien-Erfüllung validieren
- Schutzregeln überprüfen
- Bei Mängeln zurück an Programmierer/CTO

**Pattern:** Quality-Gate, Schleifen-Vermeidung

---

## Agenten-Komposition

```
CEO (Ziel)
    │
    └─→ CTO (Architektur)
            │
            └─→ Programmierer (Code)
                    │
                    └─→ Reviewer (Qualität)
                            │
                            └─→ (bei Mangel) → Feedback-Schleife
```

## Quellen

- ChatDev: CEO/CTO/Programmierer/Reviewer-Rollen
- multi-agent-code-review: Spezialisierte Agenten
- Original Decision Tree Datei: Phase 7-10
