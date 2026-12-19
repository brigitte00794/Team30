# Exigences — 16 MCP

**Pourquoi :** pendant la journée, Copilot code plus juste s'il peut interroger les données, ouvrir le site et lire la
documentation à jour. En bonus, Dicte exposé en MCP montre la « mémoire partagée » de l'entreprise dans n'importe quel
assistant (Kaoly pourrait le brancher lundi).
**Enjeu :** vitesse de développement (P1) ; créativité et vision (P3).

## Exigence MCP-1 — Serveurs pour développer (P1)
1. **MCP-1.1** LE SYSTÈME DOIT fournir `.vscode/mcp.json` avec : DuckDB en lecture seule sur `data/brevane.duckdb`, Playwright (tester l'URL en ligne et le mobile), Context7 (documentation à jour de FastAPI, Motion, Tailwind).
2. **MCP-1.2** LE SYSTÈME DOIT fournir `scripts/construire_duckdb.py` qui crée `data/brevane.duckdb` depuis les CSV (fichier ignoré par git).
3. **MCP-1.3** LE SYSTÈME DOIT ne mettre aucun secret dans `.vscode/mcp.json`.

## Exigence MCP-2 — Serveur MCP Dicte (P3, bonus)
1. **MCP-2.1** LE SYSTÈME DOIT exposer en lecture seule les outils `comprendre_bon`, `decider_bon`, `fuite_facturation`, `a_facturer_lundi`, `expliquer_decision`, avec annotations `readOnlyHint: true`.
2. **MCP-2.2** LE SYSTÈME DOIT réutiliser exactement les fonctions des specs 02 à 11 (aucune logique en double).
3. **MCP-2.3** LE SYSTÈME DOIT être documenté dans le README comme démonstration de vision, pas comme livrable principal.
