"""Prova mínima do ambiente e verificação automatizada do Bloco 0 (Stage 2).

Cobre integralmente:
1. Saúde do servidor local (`GET /health`) e precedência sobre arquivos estáticos;
2. Roteiro `RV-INF-APP` (`backend/app.py`: roteador `/api`, estáticos `/`, erros 422 e 500 em PT-BR);
3. Roteiro `RV-INF-SCH` (`backend/schemas.py`: 8 modelos Pydantic v2 do contrato congelado);
4. Roteiro `RV-INF-UI` (`frontend/index.html`, `styles.css` e `api.js` sem recursos externos);
5. Presença dos três textos-base UTF-8, fontes TrueType locais e isolamento `opencode.json`.
"""

from __future__ import annotations

import re
import asyncio
import json
from pathlib import Path

from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from pydantic import ValidationError
import pytest

from backend.app import (
    app,
    tratar_erro_interno_inesperado,
    tratar_erro_validacao_requisicao,
)
from backend.schemas import (
    ErroInternoResponse,
    ErroValidacaoResponse,
    ExportacaoRequest,
    ExportacaoResultado,
    ListaModelosResponse,
    ModeloItem,
    RascunhoGeradoResponse,
    RascunhoRequest,
)

client = TestClient(app)


# --- RV-INF-APP ---
def test_health_endpoint_responde_200() -> None:
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_inf_app_roteador_api_e_arquivos_estaticos_mesma_origem() -> None:
    prefixos_rotas = [getattr(r, "path", "") for r in app.routes]
    assert "/health" in prefixos_rotas

    resp_html = client.get("/")
    assert resp_html.status_code == 200
    assert "text/html" in resp_html.headers.get("content-type", "")
    assert 'lang="pt-BR"' in resp_html.text

    resp_css = client.get("/styles.css")
    assert resp_css.status_code == 200
    assert "--cor-primaria" in resp_css.text

    resp_js = client.get("/api.js")
    assert resp_js.status_code == 200
    assert "export async function listarModelos" in resp_js.text


def test_inf_app_tratadores_padronizados_422_e_500_em_portugues() -> None:
    assert RequestValidationError in app.exception_handlers
    assert Exception in app.exception_handlers

    exc_422 = RequestValidationError(
        errors=[
            {"loc": ("body", "prazo"), "msg": "Input should be a valid string", "type": "string_type"},
            {"loc": ("body", "destinatario"), "msg": "Input should be a valid string", "type": "string_type"},
        ]
    )
    resp_422 = asyncio.run(tratar_erro_validacao_requisicao(None, exc_422))  # type: ignore[arg-type]
    assert resp_422.status_code == 422
    dados_422 = json.loads(resp_422.body.decode("utf-8"))
    assert dados_422["resumo"] == "Dados de entrada inválidos na requisição."
    assert list(dados_422["erros_por_campo"].keys()) == ["destinatario", "prazo"]
    assert "Input should be" not in resp_422.body.decode("utf-8")

    resp_500 = asyncio.run(tratar_erro_interno_inesperado(None, RuntimeError("falha simulada")))  # type: ignore[arg-type]
    assert resp_500.status_code == 500
    dados_500 = json.loads(resp_500.body.decode("utf-8"))
    assert dados_500 == {
        "resumo": "Erro interno ao processar a solicitação no servidor local."
    }


# --- RV-INF-SCH ---
def test_inf_sch_modelos_pydantic_conformes_ao_contrato() -> None:
    item = ModeloItem(id="01_solicitacao_informacoes", titulo="Solicitação de informações")
    lista = ListaModelosResponse(modelos=[item])
    assert len(lista.modelos) == 1

    # RascunhoRequest aceita campos vazios ou omitidos sem erro em inglês do Pydantic
    req_vazia = RascunhoRequest()
    assert req_vazia.modelo is None
    assert req_vazia.prazo is None

    req_preenchida = RascunhoRequest(
        modelo="01_solicitacao_informacoes",
        destinatario="",
        ativo="SRV-01",
        situacao="Disco em 90%",
        acao="Limpar logs",
        prazo=None,
    )
    assert req_preenchida.destinatario == ""

    # Tipo incompatível (ex.: número em vez de string) é rejeitado pelo Pydantic v2
    with pytest.raises(ValidationError):
        RascunhoRequest(destinatario=12345)  # type: ignore[arg-type]

    gerado = RascunhoGeradoResponse(
        modelo="01_solicitacao_informacoes",
        assunto="Assunto",
        corpo="Corpo",
        prazo_formatado=None,
    )
    assert gerado.prazo_formatado is None

    exp_req = ExportacaoRequest(ativo="SRV-01", formato="pdf")
    assert exp_req.ativo == "SRV-01"
    assert exp_req.formato == "pdf"

    exp_res = ExportacaoResultado(
        conteudo=b"conteudo",
        nome_arquivo="arquivo.txt",
        media_type="text/plain; charset=utf-8",
    )
    assert exp_res.conteudo == b"conteudo"

    erro_val = ErroValidacaoResponse(
        resumo="Preencha o campo.",
        erros_por_campo={"ativo": "O campo Ativo ou referência é obrigatório."},
    )
    assert "ativo" in erro_val.erros_por_campo

    erro_int = ErroInternoResponse(resumo="Erro interno.")
    assert erro_int.resumo == "Erro interno."


# --- RV-INF-UI ---
def test_inf_ui_arquivos_web_locais_e_sem_recursos_externos() -> None:
    html = Path("frontend/index.html").read_text(encoding="utf-8")
    css = Path("frontend/styles.css").read_text(encoding="utf-8")
    js = Path("frontend/api.js").read_text(encoding="utf-8")

    assert "<!DOCTYPE html>" in html
    assert 'lang="pt-BR"' in html
    assert 'charset="utf-8"' in html.lower()
    assert 'href="/styles.css"' in html
    assert 'src="/integracao.js"' in html

    for token_css in (
        "--cor-fundo",
        "--cor-superficie",
        "--cor-cabecalho",
        "--cor-texto",
        "--cor-texto-suave",
        "--cor-borda",
        "--cor-primaria",
        "--cor-exportar",
        "--cor-erro",
        ".erro-campo",
    ):
        assert token_css in css, f"Token/seletor ausente em styles.css: {token_css}"
    #assert "@import" not in css.lower()
    css_sem_comentarios = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    assert "@import" not in css_sem_comentarios.lower()


    for assinatura_js in (
        "export async function listarModelos",
        "export async function gerarRascunho",
        "export async function exportarRascunho",
        "/api/modelos",
        "/api/rascunhos/gerar",
        "/api/rascunhos/exportar",
        "Content-Disposition",
        '"conexao"',
    ):
        assert assinatura_js in js, f"Elemento de contrato ausente em api.js: {assinatura_js}"

    for nome, conteudo in (("index.html", html), ("styles.css", css), ("api.js", js)):
        assert "http://" not in conteudo.lower(), f"URL externa http:// em {nome}"
        assert "https://" not in conteudo.lower(), f"URL externa https:// em {nome}"


# --- Base Congelada (Templates, Fontes e Isolamento OpenCode) ---
def test_templates_e_fontes_congelados_presentes() -> None:
    arquivos_templates = [
        Path("templates/01_solicitacao_informacoes.txt"),
        Path("templates/02_acao_preventiva.txt"),
        Path("templates/03_solicitacao_retorno.txt"),
    ]
    for arq in arquivos_templates:
        assert arq.is_file(), f"Texto-base ausente: {arq}"
        conteudo = arq.read_text(encoding="utf-8")
        assert conteudo.strip() != "", f"Texto-base vazio: {arq}"
        assert conteudo.startswith("ASSUNTO: "), f"Cabeçalho inválido em: {arq}"

    for fonte in (
        Path("assets/fonts/DejaVuSans.ttf"),
        Path("assets/fonts/DejaVuSans-Bold.ttf"),
    ):
        assert fonte.is_file(), f"Fonte local ausente: {fonte}"
        assert fonte.stat().st_size > 100_000, f"Fonte corrompida ou truncada: {fonte}"


def test_isolamento_opencode_configurado() -> None:
    assert not Path("AGENTS.md").exists(), "AGENTS.md não deve existir no repositório."

    arq_cfg = Path("opencode.json")
    assert arq_cfg.is_file(), "Configuração versionada opencode.json ausente."
    cfg = json.loads(arq_cfg.read_text(encoding="utf-8"))

    assert "deepseek-v4-1-flash" in cfg.get("model", "")
    assert cfg.get("instructions") == []
    assert cfg.get("plugin") == []
    assert cfg.get("mcp") == {}

    permissoes = cfg.get("permission", {})
    assert permissoes.get("edit") == "allow"
    assert permissoes.get("bash") == "deny"
    assert permissoes.get("webfetch") == "deny"
    assert permissoes.get("external_directory") == "deny"
