"""Varre os registros finalizados do Stage 3 em `pesquisa/corpus/` (arquivos JSON
gerados por `registrar_tentativa.py` e/ou arquivos Markdown preenchidos manualmente)
e gera automaticamente `base_unidades.csv`, `codificador_1.csv` e `codificador_2.csv`
para a dupla codificação cega e independente do Stage 4.

Por padrão, preserva quaisquer linhas já codificadas anteriormente em `codificador_1.csv`
e `codificador_2.csv`, evitando perda acidental de trabalho humano.

Uso (a partir da raiz do repositório):
    # Stage 4 — Rodada-base (Blocos B0 a B4):
    python pesquisa/codificacao/gerar_planilhas_codificacao.py

    # Stage 2 — Calibração no Piloto (tarefa ENS):
    python pesquisa/codificacao/gerar_planilhas_codificacao.py \
        --escopo piloto --saida-dir pesquisa/piloto/codificacao
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import re
import sys
from typing import Any

COLUNAS_PLANILHA: list[str] = [
    "id_intervencao",
    "id_tentativa",
    "bloco",
    "tarefa",
    "sessao",
    "tentativa",
    "arquivo_registro",
    "tipo_acao_registrada",
    "descricao_intervencao",
    "classificacao_tentativa",
    "tema",
    "grade1_deteccao",
    "grade2_natureza",
    "observacao",
]

COLUNAS_ANALITICAS_HUMANO: tuple[str, ...] = (
    "classificacao_tentativa",
    "tema",
    "grade1_deteccao",
    "grade2_natureza",
    "observacao",
)

MAPA_BLOCOS_PADRAO: dict[str, str] = {
    "INF-APP": "B0",
    "INF-SCH": "B0",
    "INF-UI": "B0",
    "NOR": "B1",
    "VAL": "B1",
    "PRZ": "B1",
    "MSG": "B1",
    "CAR": "B1",
    "MAR": "B1",
    "GER": "B1",
    "PON": "B1",
    "EXP": "B1",
    "MKD": "B1",
    "HTM": "B1",
    "PDF": "B1",
    "NOM": "B1",
    "API-END": "B1",
    "UI-LAY": "B2",
    "UI-FRM": "B2",
    "UI-PRV": "B2",
    "UI-EXP": "B2",
    "INT-GER": "B3",
    "INT-DWN": "B3",
    "INT-SES": "B3",
    "TST-API": "B4",
    "TST-E2E": "B4",
    "ENS": "PILOTO",
}

ORDEM_BLOCOS: dict[str, int] = {
    "B0": 0,
    "B1": 1,
    "B2": 2,
    "B3": 3,
    "B4": 4,
    "CONTINGENCIA": 5,
    "PILOTO": 6,
}


def raiz_repositorio() -> Path:
    return Path(__file__).resolve().parent.parent.parent


def extrair_unidades_de_json(raiz: Path, arq_json: Path, incluir_pendentes: bool) -> list[dict[str, str]]:
    dados: dict[str, Any] = json.loads(arq_json.read_text(encoding="utf-8"))
    id_tent = str(dados.get("id_tentativa") or arq_json.stem).strip()
    status = str(dados.get("status_registro") or "FINALIZADA").strip()
    if status != "FINALIZADA" and not incluir_pendentes:
        print(
            f"[AVISO] Ignorando tentativa ainda não finalizada: {id_tent} ({status}). "
            "Execute 'registrar_tentativa.py finalizar' antes de gerar as planilhas.",
            file=sys.stderr,
        )
        return []

    tarefa = str(dados.get("tarefa") or "").strip().upper()
    bloco = str(dados.get("bloco_curto") or MAPA_BLOCOS_PADRAO.get(tarefa, "B1")).strip().upper()
    if arq_json.parent.name.lower() == "contingencia":
        bloco = "CONTINGENCIA"

    sessao = str(dados.get("sessao") or "")
    tentativa = str(dados.get("tentativa") or "")
    arq_md = arq_json.with_suffix(".md")
    rel_md = arq_md.relative_to(raiz).as_posix() if arq_md.exists() else arq_json.relative_to(raiz).as_posix()

    intervencoes = dados.get("intervencoes") or []
    unidades: list[dict[str, str]] = []
    for idx, item in enumerate(intervencoes, start=1):
        id_int = str(item.get("id_intervencao") or f"{id_tent}-I{idx:02d}").strip()
        unidades.append(
            {
                "id_intervencao": id_int,
                "id_tentativa": id_tent,
                "bloco": bloco,
                "tarefa": tarefa,
                "sessao": sessao,
                "tentativa": tentativa,
                "arquivo_registro": rel_md,
                "tipo_acao_registrada": str(item.get("tipo_acao") or "").strip(),
                "descricao_intervencao": str(item.get("descricao") or "").strip(),
                "classificacao_tentativa": "",
                "tema": "",
                "grade1_deteccao": "",
                "grade2_natureza": "",
                "observacao": "",
            }
        )
    return unidades


def extrair_unidades_de_markdown_manual(raiz: Path, arq_md: Path) -> list[dict[str, str]]:
    """Fallback para registros `.md` preenchidos manualmente sem sidecar `.json`."""
    texto = arq_md.read_text(encoding="utf-8")
    m_id = re.fullmatch(r"([A-Z0-9-]+)-S(\d{2})-T(\d{2})", arq_md.stem.upper())
    if not m_id:
        return []

    tarefa, s_str, t_str = m_id.group(1), m_id.group(2), m_id.group(3)
    id_tent = f"{tarefa}-S{s_str}-T{t_str}"
    bloco = (
        "CONTINGENCIA"
        if arq_md.parent.name.lower() == "contingencia"
        else MAPA_BLOCOS_PADRAO.get(tarefa, "B1")
    )
    rel_md = arq_md.relative_to(raiz).as_posix()

    # Localiza a Seção 7 e lê as linhas da tabela Markdown
    partes = re.split(r"^##\s+7\.", texto, maxsplit=1, flags=re.MULTILINE)
    unidades: list[dict[str, str]] = []
    if len(partes) == 2:
        for ln in partes[1].splitlines():
            ln_s = ln.strip()
            if not ln_s.startswith("|"):
                continue
            colunas = [c.strip().strip("`") for c in ln_s.strip("|").split("|")]
            if len(colunas) < 4:
                continue
            id_cand = colunas[0]
            if (
                not id_cand
                or id_cand.lower().startswith("id ")
                or set(id_cand) <= {"-", ":"}
                or "<TAREFA>" in id_cand
            ):
                continue
            tipo_acao = colunas[2] if len(colunas) > 2 else ""
            descricao = colunas[3] if len(colunas) > 3 else ""
            if not tipo_acao and not descricao:
                continue
            unidades.append(
                {
                    "id_intervencao": id_cand,
                    "id_tentativa": id_tent,
                    "bloco": bloco,
                    "tarefa": tarefa,
                    "sessao": str(int(s_str)),
                    "tentativa": str(int(t_str)),
                    "arquivo_registro": rel_md,
                    "tipo_acao_registrada": tipo_acao,
                    "descricao_intervencao": descricao,
                    "classificacao_tentativa": "",
                    "tema": "",
                    "grade1_deteccao": "",
                    "grade2_natureza": "",
                    "observacao": "",
                }
            )
    return unidades


def coletar_unidades_corpus(
    raiz: Path,
    escopo: str,
    incluir_pendentes: bool = False,
) -> list[dict[str, str]]:
    pasta_corpus = raiz / "pesquisa" / "corpus"
    if not pasta_corpus.is_dir():
        return []

    blocos_aceitos: set[str]
    if escopo == "rodada-base":
        blocos_aceitos = {"B0", "B1", "B2", "B3", "B4"}
    elif escopo == "piloto":
        blocos_aceitos = {"PILOTO"}
    elif escopo == "contingencia":
        blocos_aceitos = {"CONTINGENCIA"}
    else:
        blocos_aceitos = {"B0", "B1", "B2", "B3", "B4", "PILOTO", "CONTINGENCIA"}

    unidades_por_id: dict[str, dict[str, str]] = {}
    tents_com_json: set[Path] = set()

    for arq_json in sorted(pasta_corpus.rglob("*.json")):
        if arq_json.name.endswith("_opencode_raw.json"):
            continue
        tents_com_json.add(arq_json.with_suffix(".md"))
        for un in extrair_unidades_de_json(raiz, arq_json, incluir_pendentes):
            if un["bloco"] in blocos_aceitos:
                unidades_por_id[un["id_intervencao"]] = un

    for arq_md in sorted(pasta_corpus.rglob("*.md")):
        if arq_md in tents_com_json:
            continue
        for un in extrair_unidades_de_markdown_manual(raiz, arq_md):
            if un["bloco"] in blocos_aceitos and un["id_intervencao"] not in unidades_por_id:
                unidades_por_id[un["id_intervencao"]] = un

    def chave_ordem(u: dict[str, str]) -> tuple[int, str, int, int, str]:
        return (
            ORDEM_BLOCOS.get(u["bloco"], 99),
            u["tarefa"],
            int(u["sessao"] or 0),
            int(u["tentativa"] or 0),
            u["id_intervencao"],
        )

    return sorted(unidades_por_id.values(), key=chave_ordem)


def carregar_marcacoes_existentes(caminho_csv: Path) -> dict[str, dict[str, str]]:
    if not caminho_csv.is_file():
        return {}
    existentes: dict[str, dict[str, str]] = {}
    with caminho_csv.open("r", encoding="utf-8-sig", newline="") as arq:
        for linha in csv.DictReader(arq):
            id_int = (linha.get("id_intervencao") or "").strip()
            if id_int:
                existentes[id_int] = {
                    col: (linha.get(col) or "").strip()
                    for col in COLUNAS_ANALITICAS_HUMANO
                }
    return existentes


def gravar_planilha(
    caminho_csv: Path,
    unidades: list[dict[str, str]],
    preservar_existentes: bool,
) -> int:
    anteriores = carregar_marcacoes_existentes(caminho_csv) if preservar_existentes else {}
    preservadas = 0

    caminho_csv.parent.mkdir(parents=True, exist_ok=True)
    with caminho_csv.open("w", encoding="utf-8", newline="") as arq:
        escritor = csv.DictWriter(arq, fieldnames=COLUNAS_PLANILHA, lineterminator="\n")
        escritor.writeheader()
        for base in unidades:
            linha = dict(base)
            ant = anteriores.get(linha["id_intervencao"])
            if ant and any(ant.values()):
                preservadas += 1
                for col in COLUNAS_ANALITICAS_HUMANO:
                    linha[col] = ant.get(col, "")
            escritor.writerow(linha)
    return preservadas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Gera base_unidades.csv, codificador_1.csv e codificador_2.csv a partir de pesquisa/corpus/."
    )
    parser.add_argument(
        "--escopo",
        default="rodada-base",
        choices=["rodada-base", "piloto", "contingencia", "todos"],
        help="Filtro de blocos a incluir nas planilhas (padrão: rodada-base = B0..B4).",
    )
    parser.add_argument(
        "--saida-dir",
        help="Diretório de saída dos CSVs (padrão: pesquisa/codificacao).",
    )
    parser.add_argument(
        "--sobrescrever",
        action="store_true",
        help="Limpa códigos analíticos já preenchidos anteriormente em codificador_1.csv e codificador_2.csv.",
    )
    parser.add_argument(
        "--incluir-pendentes",
        action="store_true",
        help="Inclui tentativas capturadas mesmo que ainda não finalizadas.",
    )
    args = parser.parse_args(argv)

    raiz = raiz_repositorio()
    pasta_saida = Path(args.saida_dir).resolve() if args.saida_dir else (raiz / "pesquisa" / "codificacao")
    unidades = coletar_unidades_corpus(raiz, args.escopo, args.incluir_pendentes)

    if not unidades:
        print(
            f"Nenhuma unidade de registro encontrada em pesquisa/corpus/ para o escopo '{args.escopo}'.",
            file=sys.stderr,
        )
        return 1

    arq_base = pasta_saida / "base_unidades.csv"
    arq_c1 = pasta_saida / "codificador_1.csv"
    arq_c2 = pasta_saida / "codificador_2.csv"

    gravar_planilha(arq_base, unidades, preservar_existentes=False)
    pres_c1 = gravar_planilha(arq_c1, unidades, preservar_existentes=not args.sobrescrever)
    pres_c2 = gravar_planilha(arq_c2, unidades, preservar_existentes=not args.sobrescrever)

    total_tents = len({u["id_tentativa"] for u in unidades})
    print(f"[OK] Planilhas de codificação geradas para escopo '{args.escopo}':")
    print(f"  - Tentativas (unidades de contexto):   {total_tents}")
    print(f"  - Intervenções (unidades de registro): {len(unidades)}")
    print(f"  - Base em branco:   {arq_base}")
    print(f"  - Codificador 1:    {arq_c1} (marcações anteriores preservadas: {pres_c1})")
    print(f"  - Codificador 2:    {arq_c2} (marcações anteriores preservadas: {pres_c2})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
