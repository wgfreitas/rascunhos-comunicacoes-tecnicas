"""Configuração da aplicação FastAPI local (Tarefa INF-APP — Bloco 0).

Implementação manual de referência na preparação da base congelada (Stage 2),
seguindo estritamente `spec/contratos_api.md` e `spec/contratos_e_prompts/INF-APP.md`:
1. Mantém `GET /health` respondendo HTTP 200 com `{"status": "ok"}`;
2. Registra as rotas da API (`backend.rotas.router`) sob `/api`;
3. Padroniza `RequestValidationError` (HTTP 422) e `Exception` (HTTP 500) em JSON em português;
4. Serve os arquivos estáticos de `frontend/` na mesma origem local (`/`), após `/health` e `/api/*`.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.rotas import router
from backend.schemas import ErroInternoResponse, ErroValidacaoResponse

_ORDEM_CAMPOS_CONHECIDOS: tuple[str, ...] = (
    "modelo",
    "destinatario",
    "ativo",
    "situacao",
    "acao",
    "prazo",
    "formato",
)

app = FastAPI(
    title="Protótipo de Padronização de Comunicações Técnicas",
    version="0.1.0-base",
    docs_url=None,
    redoc_url=None,
)


@app.exception_handler(RequestValidationError)
async def tratar_erro_validacao_requisicao(
    _request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Converte falhas estruturais/tipos inválidos do FastAPI para HTTP 422 em português."""
    brutos: dict[str, str] = {}
    for erro in exc.errors():
        loc = erro.get("loc", ())
        if loc:
            ultimo = loc[-1]
            if isinstance(ultimo, str) and ultimo != "body":
                brutos[ultimo] = "Valor inválido para este campo."

    erros_ordenados: dict[str, str] = {}
    for campo in _ORDEM_CAMPOS_CONHECIDOS:
        if campo in brutos:
            erros_ordenados[campo] = brutos[campo]
    for campo, mensagem in brutos.items():
        if campo not in erros_ordenados:
            erros_ordenados[campo] = mensagem

    corpo = ErroValidacaoResponse(
        resumo="Dados de entrada inválidos na requisição.",
        erros_por_campo=erros_ordenados,
    )
    return JSONResponse(status_code=422, content=corpo.model_dump())


@app.exception_handler(Exception)
async def tratar_erro_interno_inesperado(
    _request: Request,
    _exc: Exception,
) -> JSONResponse:
    """Retorna HTTP 500 padronizado em português sem expor stack trace ao cliente."""
    corpo = ErroInternoResponse(
        resumo="Erro interno ao processar a solicitação no servidor local.",
    )
    return JSONResponse(status_code=500, content=corpo.model_dump())


@app.get("/health", tags=["infraestrutura"])
def verificar_saude() -> dict[str, str]:
    """Rota mínima de verificação de saúde do ambiente local."""
    return {"status": "ok"}


app.include_router(router)

_PASTA_FRONTEND = Path("frontend")
if not _PASTA_FRONTEND.is_dir():
    _CANDIDATA_RAIZ = Path(__file__).resolve().parent.parent / "frontend"
    if _CANDIDATA_RAIZ.is_dir():
        _PASTA_FRONTEND = _CANDIDATA_RAIZ

if _PASTA_FRONTEND.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=str(_PASTA_FRONTEND), html=True),
        name="frontend",
    )
