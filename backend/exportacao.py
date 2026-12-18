"""Funções de exportação e nomeação de arquivos (Bloco 1: EXP, MKD, HTM, PDF, NOM).

Regra de dependências (Critério S4):
- EXP, MKD, HTM e NOM: exclusivamente biblioteca-padrão do Python.
- PDF: biblioteca-padrão do Python + `fpdf2` com fontes locais em `assets/fonts/`.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path


def preparar_txt(assunto: str, corpo: str) -> bytes:
    """EXP — Gera conteúdo TXT em UTF-8."""
    raise NotImplementedError("Tarefa EXP ainda não implementada.")


def preparar_markdown(assunto: str, corpo: str) -> bytes:
    """MKD — Gera conteúdo Markdown em UTF-8 neutralizando caracteres de formatação."""
    raise NotImplementedError("Tarefa MKD ainda não implementada.")


def preparar_html(assunto: str, corpo: str) -> bytes:
    """HTM — Gera documento HTML5 completo em UTF-8, sem recursos externos."""
    raise NotImplementedError("Tarefa HTM ainda não implementada.")


def preparar_pdf(
    assunto: str,
    corpo: str,
    caminho_fonte_regular: Path,
    caminho_fonte_negrito: Path,
) -> bytes:
    """PDF — Gera arquivo PDF em memória (bytes) usando fpdf2 e fontes locais."""
    raise NotImplementedError("Tarefa PDF ainda não implementada.")


def nomear_arquivo(
    codigo_modelo: str,
    ativo: str,
    data_referencia: date,
    formato: str,
) -> str:
    """NOM — Monta nome seguro de arquivo (<modelo>_<ativo>_<aaaa-mm-dd>.<ext>)."""
    raise NotImplementedError("Tarefa NOM ainda não implementada.")
