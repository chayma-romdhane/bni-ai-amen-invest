"""Exporte le contrat OpenAPI dans docs/openapi.json."""
import json
from pathlib import Path

from app.main import app

sortie = Path(__file__).resolve().parents[2] / "docs" / "openapi.json"
sortie.parent.mkdir(exist_ok=True)
sortie.write_text(json.dumps(app.openapi(), ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Contrat écrit dans {sortie}")