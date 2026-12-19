# Design — 16 MCP

## Développement : `.vscode/mcp.json` (fourni dans ce kit)
- `duckdb` : `uvx mcp-server-motherduck --db-path data/brevane.duckdb --read-only` (vérifier l'option avec `--help` : elle
  change selon les versions).
- `playwright` : `npx @playwright/mcp@latest` — ouvrir l'URL en ligne, émuler un iPhone, prendre des captures.
- `context7` : `npx -y @upstash/context7-mcp` — documentation à jour.
Dans VS Code : Copilot Chat en mode Agent → icône des outils → activer les serveurs ; accepter la première exécution.

## Bonus : `backend/app/mcp_dicte.py` (FastMCP, stdio)
```python
from fastmcp import FastMCP
mcp = FastMCP("dicte")
LECTURE = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False}
@mcp.tool(annotations=LECTURE)
def decider_bon(texte: str, technicien: str) -> dict:
    """Comprend un bon dicté et renvoie les décisions (facture, garantie, pièce, fluides…) avec clauses et preuves."""
```
Lancement local : `uv run python -m backend.app.mcp_dicte`. Pas exigé en ligne.
