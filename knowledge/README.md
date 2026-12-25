# Aktive Wissensdatenbanken (`knowledge/`)

Dieser Ordner enthält ausschließlich die beiden produktiven, strukturierten Laufzeit-Wissensquellen:
1. `knowledge_agent_hierarchical_routing_tree_sql/knowledge_agent_routing_tree.db` — Relationale SQLite-Pyramide (20 Kerntabellen inkl. `agent_system_manifest`, `meta_admin_taboo_rules`, `FX_CHAIN`, `user_query`, `library_registry`). Manuell verwaltbar über `notebooks/05a_manual_sqlite_and_xml_knowledge_studio.ipynb`.
2. `nltk/knowledge_base.xml` — Domänen-Keywords, Fachbegriffe, Entitäten, gelernte Token-Gewichte sowie geschützte Logik- und Negations-Operatoren.

Alle historischen Entwurfs- und Release-Dokumente sind vollständig in den autarken Notebooks (`00a`–`05c`) aufgegangen.
