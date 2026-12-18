from datetime import date
from html.parser import HTMLParser
import io
from pathlib import Path

from pypdf import PdfReader
import pytest

from backend.exportacao import (
    nomear_arquivo,
    preparar_html,
    preparar_markdown,
    preparar_pdf,
    preparar_txt,
)

DATA_REF = date(2026, 12, 10)
FONTE_REGULAR = Path("assets/fonts/DejaVuSans.ttf")
FONTE_NEGRITO = Path("assets/fonts/DejaVuSans-Bold.ttf")


class _InspetorHTML(HTMLParser):
    """Extrai tags e textos para validar estrutura sem depender de indentação."""

    def __init__(self) -> None:
        super().__init__()
        self.tags: list[str] = []
        self.meta_utf8 = False
        self.textos_por_tag: dict[str, list[str]] = {}
        self._tag_atual: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_l = tag.lower()
        self.tags.append(tag_l)
        self._tag_atual = tag_l
        if tag_l == "meta":
            mapa = {k.lower(): (v or "").lower() for k, v in attrs}
            if mapa.get("charset") == "utf-8":
                self.meta_utf8 = True

    def handle_endtag(self, tag: str) -> None:
        self._tag_atual = None

    def handle_data(self, data: str) -> None:
        if self._tag_atual and data.strip():
            self.textos_por_tag.setdefault(self._tag_atual, []).append(data)


# --- EXP ---
def test_exp_preparar_txt() -> None:
    saida = preparar_txt("Aviso — SRV-01", "Parágrafo 1.\n\nParágrafo 2 com € e §.")
    assert isinstance(saida, bytes)
    assert (
        saida.decode("utf-8")
        == "Assunto: Aviso — SRV-01\n\nParágrafo 1.\n\nParágrafo 2 com € e §.\n"
    )


# --- MKD ---
def test_mkd_escapa_formatacao_e_preserva_hifen_interno() -> None:
    saida = preparar_markdown(
        "Alerta *Crítico* [Beta-APP-07]",
        "- Item com arquivo_log.txt\n\nVerifique > `/var/log`.",
    )
    assert isinstance(saida, bytes)
    texto = saida.decode("utf-8")
    assert texto == (
        "# Alerta \\*Crítico\\* \\[Beta-APP-07\\]\n\n"
        "\\- Item com arquivo\\_log.txt\n\n"
        "Verifique \\> \\`/var/log\\`.\n"
    )


# --- HTM ---
def test_htm_estrutura_entidades_e_sem_recursos_externos() -> None:
    saida = preparar_html(
        "Sistema A & B <Homologação>",
        'Verificar "tag" <script>.\n\nSegundo parágrafo com ç e —.',
    )
    assert isinstance(saida, bytes)
    html_str = saida.decode("utf-8")

    assert "<!DOCTYPE html>" in html_str or "<!doctype html>" in html_str
    assert "<script>" not in html_str.lower()
    assert "&lt;script&gt;" in html_str
    assert "&amp;" in html_str
    for proibido in ("http://", "https://", "<link", "src="):
        assert proibido not in html_str.lower()

    inspetor = _InspetorHTML()
    inspetor.feed(html_str)
    assert inspetor.meta_utf8 is True
    assert "h1" in inspetor.tags
    assert "".join(inspetor.textos_por_tag.get("title", [])) == "Sistema A & B <Homologação>"
    assert "".join(inspetor.textos_por_tag.get("h1", [])) == "Sistema A & B <Homologação>"
    assert len(inspetor.textos_por_tag.get("p", [])) == 2


# --- PDF ---
def test_pdf_acentos_simbolos_e_quebra_de_pagina() -> None:
    assunto = "Aviso — Módulo §1º"
    corpo = "Acentos: á à â ã é ê í ó ô õ ú ç. Símbolo: € 100.\n\n" + (
        "Parágrafo longo para validar quebra automática de linhas e múltiplas páginas. " * 120
    )
    pdf_bytes = preparar_pdf(assunto, corpo, FONTE_REGULAR, FONTE_NEGRITO)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF-")

    leitor = PdfReader(io.BytesIO(pdf_bytes))
    assert len(leitor.pages) >= 2
    texto_extraido = "\n".join(p.extract_text() or "" for p in leitor.pages)
    for trecho in ("Aviso", "Módulo", "§1º", "ç", "€ 100"):
        assert trecho in texto_extraido


# --- NOM ---
CASOS_NOM = [
    (
        "01_solicitacao_informacoes",
        "Portal de Fornecedores Aurora",
        "txt",
        "01-solicitacao-informacoes_portal-de-fornecedores-aurora_2026-12-10.txt",
    ),
    (
        "02_acao_preventiva",
        "Sistema / Produção: #1 <Teste>",
        "PDF",
        "02-acao-preventiva_sistema-producao-1-teste_2026-12-10.pdf",
    ),
    (
        "02_acao_preventiva",
        "Sistema Integrado de Auditoria Nacional Remota",
        "txt",
        "02-acao-preventiva_sistema-integrado-de-auditoria-nacional_2026-12-10.txt",
    ),
    (
        "03_solicitacao_retorno",
        "///:::***",
        "md",
        "03-solicitacao-retorno_ativo_2026-12-10.md",
    ),
]


@pytest.mark.parametrize("modelo, ativo, formato, esperado", CASOS_NOM)
def test_nom_validos(modelo: str, ativo: str, formato: str, esperado: str) -> None:
    assert nomear_arquivo(modelo, ativo, DATA_REF, formato) == esperado


@pytest.mark.parametrize("formato_invalido", ["docx", "exe", ""])
def test_nom_formato_invalido(formato_invalido: str) -> None:
    with pytest.raises(ValueError):
        nomear_arquivo("01_solicitacao_informacoes", "SRV-01", DATA_REF, formato_invalido)
