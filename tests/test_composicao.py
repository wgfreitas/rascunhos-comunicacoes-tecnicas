from pathlib import Path

import pytest

from backend.composicao import (
    carregar_textos_base,
    compor_comunicacao,
    conferir_marcadores,
    fechar_frase,
)

PASTA_TEMPLATES = Path("templates")


# --- CAR ---
def test_car_carrega_tres_textos_reais_com_id_e_titulo() -> None:
    modelos = carregar_textos_base(PASTA_TEMPLATES)
    assert list(modelos.keys()) == [
        "01_solicitacao_informacoes",
        "02_acao_preventiva",
        "03_solicitacao_retorno",
    ]
    titulos_esperados = {
        "01_solicitacao_informacoes": "Solicitação de informações",
        "02_acao_preventiva": "Sugestão de ação preventiva",
        "03_solicitacao_retorno": "Solicitação de retorno",
    }
    for chave, dados in modelos.items():
        assert set(dados.keys()) == {"id", "titulo", "conteudo"}
        assert dados["id"] == chave
        assert dados["titulo"] == titulos_esperados[chave]
        assert dados["conteudo"].strip() != ""
        assert "\r\n" not in dados["conteudo"]


def test_car_arquivo_ausente(tmp_path: Path) -> None:
    (tmp_path / "01_solicitacao_informacoes.txt").write_text("ok", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="02_acao_preventiva.txt"):
        carregar_textos_base(tmp_path)


def test_car_arquivo_vazio(tmp_path: Path) -> None:
    (tmp_path / "01_solicitacao_informacoes.txt").write_text("ok", encoding="utf-8")
    (tmp_path / "02_acao_preventiva.txt").write_text("   \n\t ", encoding="utf-8")
    (tmp_path / "03_solicitacao_retorno.txt").write_text("ok", encoding="utf-8")
    with pytest.raises(ValueError, match="02_acao_preventiva.txt"):
        carregar_textos_base(tmp_path)


# --- MAR ---
def test_mar_templates_reais_validos() -> None:
    modelos = carregar_textos_base(PASTA_TEMPLATES)
    for item in modelos.values():
        assert conferir_marcadores(item["conteudo"]) == {
            "ausentes": [],
            "desconhecidos": [],
            "malformados": [],
        }


CASOS_MAR = [
    (
        "Olá {destinatario}, {extra}, {} e {ativo",
        {
            "ausentes": ["acao", "ativo", "prazo", "situacao"],
            "desconhecidos": ["extra"],
            "malformados": ["{}", "{ativo"],
        },
    ),
]


@pytest.mark.parametrize("texto, esperado", CASOS_MAR)
def test_mar_problemas(texto: str, esperado: dict[str, list[str]]) -> None:
    assert conferir_marcadores(texto) == esperado


# --- GER ---
TEMPLATE_EXEMPLO = (
    "ASSUNTO: Aviso — {ativo}\n\n"
    "CORPO:\n"
    "Prezado(a) {destinatario},\n\n"
    "Situação: {situacao}\n\n"
    "Ação: {acao}\n\n"
    "Prazo: {prazo}.\n\n"
    "Atenciosamente."
)


def test_ger_com_prazo_e_chaves_literais() -> None:
    assunto, corpo = compor_comunicacao(
        texto_base=TEMPLATE_EXEMPLO,
        destinatario="Pessoa Teste",
        ativo="SRV-01",
        situacao="Erro no parâmetro {id}.",
        acao="Validar log.",
        prazo="15 de dezembro de 2026",
    )
    assert assunto == "Aviso — SRV-01"
    assert "Erro no parâmetro {id}." in corpo
    assert "Prazo: 15 de dezembro de 2026." in corpo


def test_ger_sem_prazo_omite_linha_sem_linhas_em_branco_extras() -> None:
    assunto, corpo = compor_comunicacao(
        texto_base=TEMPLATE_EXEMPLO,
        destinatario="Pessoa Teste",
        ativo="SRV-01",
        situacao="Erro no serviço.",
        acao="Validar log.",
        prazo=None,
    )
    assert assunto == "Aviso — SRV-01"
    assert "Prazo:" not in corpo
    assert "\n\n\n" not in corpo


def test_ger_marcador_pendente_lanca_erro() -> None:
    invalido = TEMPLATE_EXEMPLO + "\nRef: {nao_existe}"
    with pytest.raises(ValueError):
        compor_comunicacao(invalido, "A", "B", "C.", "D.", None)


# --- PON ---
CASOS_PON = [
    ("Frase sem ponto", "Frase sem ponto."),
    ("Pergunta válida?", "Pergunta válida?"),
    ("Alerta urgente!", "Alerta urgente!"),
    ("Reticências demais...  ", "Reticências demais."),
    ("Terminando com ponto e vírgula;", "Terminando com ponto e vírgula."),
    ("   ", ""),
    ("Erro crítico ! ?  ", "Erro crítico."),
    ("Verificar log . . .", "Verificar log."),
    ("Confirmar??", "Confirmar."),
    ("Urgente!!", "Urgente."),
    ("Pronto..", "Pronto."),
    ("Verificar DNS v2.1 no srv.local", "Verificar DNS v2.1 no srv.local."),
    ("ver log da API", "ver log da API."),
    ('Reiniciar o serviço ("nginx")', 'Reiniciar o serviço ("nginx").'),
]


@pytest.mark.parametrize("entrada, esperado", CASOS_PON)
def test_pon_fechar_frase(entrada: str, esperado: str) -> None:
    assert fechar_frase(entrada) == esperado
