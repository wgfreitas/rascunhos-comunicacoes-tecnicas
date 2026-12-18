"""Rotas HTTP da API de rascunhos (Bloco 1: tarefa `API-END`).

Rotas previstas no contrato congelado (`spec/contratos_api.md`):
- `GET /api/modelos`
- `POST /api/rascunhos/gerar`
- `POST /api/rascunhos/exportar`
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from fastapi import APIRouter

PASTA_TEMPLATES = Path("templates")
FONTE_REGULAR = Path("assets/fonts/DejaVuSans.ttf")
FONTE_NEGRITO = Path("assets/fonts/DejaVuSans-Bold.ttf")

router = APIRouter(prefix="/api", tags=["rascunhos"])


def obter_data_hoje() -> date:
    """Retorna a data local de referência (substituível por monkeypatch nos testes)."""
    return date.today()
