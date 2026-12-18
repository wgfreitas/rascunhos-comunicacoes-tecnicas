"""Funções de validação e normalização de entradas (Bloco 1: NOR, VAL, PRZ, MSG).

Regra de dependências (Critério S4): utilizar exclusivamente a biblioteca-padrão do Python.
"""

from __future__ import annotations

from datetime import date


def normalizar_campo(texto: str) -> str:
    """NOR — Normaliza espaços, caracteres invisíveis e forma Unicode NFC."""
    raise NotImplementedError("Tarefa NOR ainda não implementada.")


def validar_campos(dados: dict[str, str | None]) -> dict[str, str]:
    """VAL — Rejeita campos obrigatórios vazios e retorna mapa {campo: 'obrigatorio'}."""
    raise NotImplementedError("Tarefa VAL ainda não implementada.")


def validar_e_formatar_prazo(prazo: str | None, data_referencia: date) -> str | None:
    """PRZ — Valida data dd/mm/aaaa (>= data_referencia) e formata por extenso."""
    raise NotImplementedError("Tarefa PRZ ainda não implementada.")


def montar_mensagem_erro(
    campos_reprovados: dict[str, str],
) -> dict[str, str | dict[str, str]]:
    """MSG — Monta mensagens individuais por campo e frase-resumo na ordem do formulário."""
    raise NotImplementedError("Tarefa MSG ainda não implementada.")
