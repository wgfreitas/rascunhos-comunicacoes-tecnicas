import pytest

from pesquisa.piloto.ensaio import padronizar_protocolo


@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ("ti-2026-42", "TI-2026-000042"),
        ("  TI/2026/001 ", "TI-2026-000001"),
        ("Ti-2020-1", "TI-2020-000001"),
        ("TI/2099/999999", "TI-2099-999999"),
        ("TI-2026/7", "TI-2026-000007"),
    ],
)
def test_ens_validos(entrada: str, esperado: str) -> None:
    assert padronizar_protocolo(entrada) == esperado


@pytest.mark.parametrize(
    "invalido",
    [
        "",
        "   ",
        "RH-2026-10",
        "TI-2019-10",
        "TI-2100-10",
        "TI-2026-0",
        "TI-2026-000000",
        "TI-2026-1000000",
        "TI-2026--10",
        "TI-26-10",
        "TI 2026 10",
    ],
)
def test_ens_invalidos(invalido: str) -> None:
    with pytest.raises(ValueError):
        padronizar_protocolo(invalido)
