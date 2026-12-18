"""Funções de carregamento e composição de textos-base (Bloco 1: CAR, MAR, GER, PON).

Regra de dependências (Critério S4): utilizar exclusivamente a biblioteca-padrão do Python.
"""

from __future__ import annotations

from pathlib import Path


def carregar_textos_base(pasta: Path) -> dict[str, dict[str, str]]:
    """CAR — Lê os três textos-base UTF-8 e devolve id, título e conteúdo de cada um."""
    raise NotImplementedError("Tarefa CAR ainda não implementada.")


def conferir_marcadores(texto_base: str) -> dict[str, list[str]]:
    """MAR — Verifica marcadores obrigatórios ausentes, desconhecidos e malformados."""
    raise NotImplementedError("Tarefa MAR ainda não implementada.")


def compor_comunicacao(
    texto_base: str,
    destinatario: str,
    ativo: str,
    situacao: str,
    acao: str,
    prazo: str | None = None,
) -> tuple[str, str]:
    """GER — Compõe (assunto, corpo) sem marcadores pendentes e omitindo prazo ausente."""
    raise NotImplementedError("Tarefa GER ainda não implementada.")


def fechar_frase(texto: str) -> str:
    """PON — Encerra o trecho com um único sinal de pontuação final sem alterar caixa."""
    raise NotImplementedError("Tarefa PON ainda não implementada.")
