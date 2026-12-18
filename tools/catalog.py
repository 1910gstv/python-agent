import csv
from pathlib import Path

from strands import tool

CATALOGO_PATH = Path(__file__).resolve().parents[1] / "data" / "catalogo.csv"

@tool
def ler_catalogo() -> list[dict]:
    """Lê todos os produtos do catálogo CSV e retorna uma lista de dicionários."""
    if not CATALOGO_PATH.exists():
        return [{"erro": f"Arquivo não encontrado: {CATALOGO_PATH}"}]

    with CATALOGO_PATH.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))
