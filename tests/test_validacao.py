from datetime import date

import pytest

from backend.validacao import (
    montar_mensagem_erro,
    normalizar_campo,
    validar_campos,
    validar_e_formatar_prazo,
)

DATA_REF = date(2026, 12, 10)

# --- NOR ---
CASOS_NOR = [
    ("  Texto\u00a0com\u200b  espaços\t\n ", "Texto com espaços"),
    ("Aten\u0063\u0327a\u0303o € 10", "Atenção € 10"),  # NFD -> NFC
    (" \u200b\u200c\u200d\ufeff\u2060\u00ad ", ""),
    ("Se\u200brvidor", "Servidor"),
    ("Aten\u0063\u0327a\u0303o", "Atenção"),
    ("\ufeff\r\n\t  Nó\u00a0\u00a0\u00ad1\u200c\u200d\u2060  \r\n", "Nó 1"),
    ("CPU >= 90% — € 50 §1º [PROD]", "CPU >= 90% — € 50 §1º [PROD]"),
]


@pytest.mark.parametrize("entrada, esperado", CASOS_NOR)
def test_nor_normalizar_campo(entrada: str, esperado: str) -> None:
    assert normalizar_campo(entrada) == esperado


# --- VAL ---
CASOS_VAL = [
    (
        {
            "modelo": "01_solicitacao_informacoes",
            "destinatario": "Pessoa Teste",
            "ativo": "Ativo-01",
            "situacao": "Situação teste",
            "acao": "Ação teste",
            "prazo": None,
        },
        {},
    ),
    (
        {
            "acao": "   ",
            "destinatario": "",
            "modelo": "01_solicitacao_informacoes",
            "ativo": "Ativo-01",
            "situacao": "Situação teste",
            "prazo": "   ",
        },
        {"destinatario": "obrigatorio", "acao": "obrigatorio"},
    ),
    (
        {
            "destinatario": "Ana",
        },
        {
            "modelo": "obrigatorio",
            "ativo": "obrigatorio",
            "situacao": "obrigatorio",
            "acao": "obrigatorio",
        },
    ),
    (
        {
            "modelo": "  ",
            "destinatario": None,
            "ativo": "\t\n ",
            "situacao": "OK",
            "acao": "OK",
        },
        {
            "modelo": "obrigatorio",
            "destinatario": "obrigatorio",
            "ativo": "obrigatorio",
        },
    ),
    (
        {
            "modelo": "02_acao_preventiva",
            "destinatario": "Pessoa Teste",
            "ativo": "Ativo-01",
            "situacao": "Situação teste",
            "acao": "Ação teste",
            "prazo": "",
            "campo_extra": "",
        },
        {},
    ),
]


@pytest.mark.parametrize("dados, esperado", CASOS_VAL)
def test_val_validar_campos(
    dados: dict[str, str | None],
    esperado: dict[str, str],
) -> None:
    resultado = validar_campos(dados)
    assert resultado == esperado
    assert list(resultado.keys()) == list(esperado.keys())


# --- PRZ ---
CASOS_PRZ_VALIDOS = [
    (None, None),
    ("", None),
    ("   ", None),
    ("10/12/2026", "10 de dezembro de 2026"),
    ("15/12/2026", "15 de dezembro de 2026"),
    ("29/02/2028", "29 de fevereiro de 2028"),
    ("01/03/2027", "1 de março de 2027"),
]


@pytest.mark.parametrize("prazo, esperado", CASOS_PRZ_VALIDOS)
def test_prz_validos(prazo: str | None, esperado: str | None) -> None:
    assert validar_e_formatar_prazo(prazo, DATA_REF) == esperado


CASOS_PRZ_INVALIDOS = [
    "09/12/2026",   # passada
    "31/02/2026",   # impossível
    "29/02/2025",   # não bissexto
    "2026-12-15",   # formato inválido
    "15/12/26",     # formato inválido
    "amanhã",       # texto livre
    "29/02/2100",   # não bissexto (regra secular)
    "5/1/2027",     # sem zero à esquerda
    "05/1/2027",    # mês sem zero à esquerda
    " 15/12/2026 ", # espaços extras não normalizados
    "15/12/2026\n", # quebra de linha
    "00/12/2026",   # dia zero
    "15/13/2026",   # mês 13
]


@pytest.mark.parametrize("prazo_invalido", CASOS_PRZ_INVALIDOS)
def test_prz_invalidos(prazo_invalido: str) -> None:
    with pytest.raises(ValueError):
        validar_e_formatar_prazo(prazo_invalido, DATA_REF)


# --- MSG ---
CASOS_MSG = [
    (
        {},
        {"resumo": "", "erros_por_campo": {}},
    ),
    (
        {"situacao": "obrigatorio"},
        {
            "resumo": "Preencha corretamente o campo: Situação.",
            "erros_por_campo": {
                "situacao": "O campo Situação é obrigatório.",
            },
        },
    ),
    (
        {"acao": "obrigatorio", "destinatario": "obrigatorio"},
        {
            "resumo": "Preencha corretamente os campos: Destinatário e Ação ou solicitação.",
            "erros_por_campo": {
                "destinatario": "O campo Destinatário é obrigatório.",
                "acao": "O campo Ação ou solicitação é obrigatório.",
            },
        },
    ),
    (
        {
            "prazo": "Informe uma data válida no formato dd/mm/aaaa.",
            "acao": "obrigatorio",
            "destinatario": "",
        },
        {
            "resumo": (
                "Preencha corretamente os campos: Destinatário, "
                "Ação ou solicitação e Prazo de retorno."
            ),
            "erros_por_campo": {
                "destinatario": "O campo Destinatário é obrigatório.",
                "acao": "O campo Ação ou solicitação é obrigatório.",
                "prazo": "Informe uma data válida no formato dd/mm/aaaa.",
            },
        },
    ),
    (
        {"modelo": "invalido"},
        {
            "resumo": "Preencha corretamente o campo: Modelo de comunicação.",
            "erros_por_campo": {
                "modelo": "Valor inválido para o campo Modelo de comunicação.",
            },
        },
    ),
]


@pytest.mark.parametrize("reprovados, esperado", CASOS_MSG)
def test_msg_montar_mensagem_erro(
    reprovados: dict[str, str],
    esperado: dict[str, str | dict[str, str]],
) -> None:
    resultado = montar_mensagem_erro(reprovados)
    assert resultado == esperado
    erros_res = resultado["erros_por_campo"]
    erros_esp = esperado["erros_por_campo"]
    assert isinstance(erros_res, dict) and isinstance(erros_esp, dict)
    assert list(erros_res.keys()) == list(erros_esp.keys())


def test_msg_chave_desconhecida() -> None:
    with pytest.raises(ValueError):
        montar_mensagem_erro({"campo_inexistente": "obrigatorio"})
