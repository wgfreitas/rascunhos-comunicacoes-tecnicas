"""Esquemas Pydantic de entrada, saída e erros padronizados da API (Tarefa INF-SCH — Bloco 0).

Implementação manual de referência na preparação da base congelada (Stage 2),
seguindo estritamente `spec/contratos_api.md` e `spec/contratos_e_prompts/INF-SCH.md`.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class ModeloItem(BaseModel):
    """Representa um modelo de comunicação disponível para seleção na interface."""

    id: str
    titulo: str


class ListaModelosResponse(BaseModel):
    """Resposta HTTP 200 da rota `GET /api/modelos`."""

    modelos: list[ModeloItem]


class RascunhoRequest(BaseModel):
    """Payload de entrada dos seis campos do formulário (`POST /api/rascunhos/gerar`).

    Os campos aceitam `str | None = None` para que strings vazias ou campos ausentes
    sejam validados pelas regras de domínio (`NOR`, `VAL`, `PRZ`, `MSG`) em português,
    sem disparo prematuro de mensagens padrão em inglês do Pydantic.
    """

    modelo: str | None = None
    destinatario: str | None = None
    ativo: str | None = None
    situacao: str | None = None
    acao: str | None = None
    prazo: str | None = None


class RascunhoGeradoResponse(BaseModel):
    """Resposta HTTP 200 da rota `POST /api/rascunhos/gerar`."""

    modelo: str
    assunto: str
    corpo: str
    prazo_formatado: str | None = None


class ExportacaoRequest(RascunhoRequest):
    """Payload de entrada da rota `POST /api/rascunhos/exportar` (6 campos + `formato`)."""

    formato: str | None = None


class ExportacaoResultado(BaseModel):
    """Estrutura interna de saída de arquivo exportado em memória."""

    conteudo: bytes
    nome_arquivo: str
    media_type: str


class ErroValidacaoResponse(BaseModel):
    """Estrutura padronizada HTTP 422 para erros de validação por campo e frase-resumo."""

    resumo: str
    erros_por_campo: dict[str, str] = Field(default_factory=dict)


class ErroInternoResponse(BaseModel):
    """Estrutura padronizada HTTP 500 para falhas internas inesperadas no servidor local."""

    resumo: str
