"""Valida planilhas de dupla codificação, calcula o Alfa de Krippendorff (nominal),
exibe contagens preliminares por bloco/categoria e exporta a lista de divergências
para arbitragem pelo terceiro integrante.

Uso:
    # Modo padrão (lê e grava em pesquisa/codificacao/):
    python pesquisa/codificacao/calcular_concordancia.py

    # Modo explícito com caminhos customizados (retrocompatível):
    python pesquisa/codificacao/calcular_concordancia.py \
        pesquisa/codificacao/codificador_1.csv \
        pesquisa/codificacao/codificador_2.csv \
        pesquisa/codificacao/divergencias_para_arbitragem.csv
"""

from __future__ import annotations

from collections import Counter
import csv
import json
import math
from pathlib import Path
import sys
from typing import Any

CODIGOS_VALIDOS: dict[str, set[str]] = {
    "bloco": {"B0", "B1", "B2", "B3", "B4", "PILOTO", "CONTINGENCIA"},
    "classificacao_tentativa": {"RES-APR", "RES-COR", "RES-DES"},
    "grade1_deteccao": {"DET-LEI", "DET-EST", "DET-TST", "DET-EXE", "DET-REP"},
    "grade2_natureza": {
        "NAT-REQ",
        "NAT-LOG",
        "NAT-SIN",
        "NAT-INT",
        "NAT-SEG",
        "NAT-CLA",
        "NAT-NEN",
    },
}


def carregar_csv(caminho: Path) -> dict[str, dict[str, str]]:
    registros: dict[str, dict[str, str]] = {}
    with caminho.open("r", encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        for linha_num, linha in enumerate(leitor, start=2):
            id_int = (linha.get("id_intervencao") or "").strip()
            if not id_int:
                raise ValueError(f"{caminho}: linha {linha_num} sem id_intervencao.")
            if id_int in registros:
                raise ValueError(f"{caminho}: id_intervencao duplicado '{id_int}'.")
            registros[id_int] = {k: (v or "").strip() for k, v in linha.items()}
    return registros


def validar_codigos(
    registros: dict[str, dict[str, str]],
    nome_arquivo: str,
) -> None:
    erros: list[str] = []
    classif_por_tentativa: dict[str, tuple[str, str]] = {}

    for id_int, dados in registros.items():
        for coluna, permitidos in CODIGOS_VALIDOS.items():
            if coluna == "bloco" and "bloco" not in dados:
                continue
            valor = dados.get(coluna, "")
            if valor not in permitidos:
                erros.append(
                    f"  - {nome_arquivo} | {id_int} | {coluna}='{valor}' "
                    f"(esperado: {sorted(permitidos)})"
                )

        id_tent = dados.get("id_tentativa", "")
        cls_atual = dados.get("classificacao_tentativa", "")
        if id_tent and cls_atual:
            if id_tent in classif_por_tentativa:
                id_ant, cls_ant = classif_por_tentativa[id_tent]
                if cls_atual != cls_ant:
                    erros.append(
                        f"  - {nome_arquivo} | tentativa {id_tent} recebeu classificações conflitantes "
                        f"entre suas intervenções ({id_ant}='{cls_ant}' vs {id_int}='{cls_atual}')."
                    )
            else:
                classif_por_tentativa[id_tent] = (id_int, cls_atual)

    if erros:
        raise ValueError("Inconsistências ou códigos inválidos encontrados:\n" + "\n".join(erros))


def krippendorff_alpha_nominal(pares: list[tuple[str, str]]) -> tuple[float, float]:
    """Retorna (concordancia_percentual, alfa_de_krippendorff) para 2 codificadores."""
    total_unidades = len(pares)
    if total_unidades == 0:
        return math.nan, math.nan

    concordancias = sum(1 for a, b in pares if a == b)
    discordancias = total_unidades - concordancias
    po = concordancias / total_unidades

    do = discordancias / total_unidades
    contagens = Counter(valor for par in pares for valor in par)
    n_total = 2 * total_unidades
    if n_total <= 1:
        return po, math.nan

    soma_pares_iguais = sum(c * (c - 1) for c in contagens.values())
    de = 1.0 - (soma_pares_iguais / (n_total * (n_total - 1)))

    if de == 0.0:
        return po, math.nan

    alpha = 1.0 - (do / de)
    return po, alpha


def apurar_metricas_e_divergencias(
    c1: dict[str, dict[str, str]],
    c2: dict[str, dict[str, str]],
    nome_c1: str = "codificador_1.csv",
    nome_c2: str = "codificador_2.csv",
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    chaves_c1 = set(c1.keys())
    chaves_c2 = set(c2.keys())
    if chaves_c1 != chaves_c2:
        so_c1 = sorted(chaves_c1 - chaves_c2)
        so_c2 = sorted(chaves_c2 - chaves_c1)
        raise ValueError(
            f"IDs divergentes entre as planilhas.\n"
            f"  Apenas em {nome_c1}: {so_c1}\n"
            f"  Apenas em {nome_c2}: {so_c2}"
        )

    validar_codigos(c1, nome_c1)
    validar_codigos(c2, nome_c2)

    ids_ordenados = sorted(chaves_c1)
    tentativas_c1 = {d["id_tentativa"]: d["classificacao_tentativa"] for d in c1.values()}
    tentativas_c2 = {d["id_tentativa"]: d["classificacao_tentativa"] for d in c2.values()}
    tents_ordenadas = sorted(tentativas_c1)

    pares_tent = [(tentativas_c1[t], tentativas_c2[t]) for t in tents_ordenadas]
    pares_g1 = [(c1[i]["grade1_deteccao"], c2[i]["grade1_deteccao"]) for i in ids_ordenados]
    pares_g2 = [(c1[i]["grade2_natureza"], c2[i]["grade2_natureza"]) for i in ids_ordenados]

    po_t, alpha_t = krippendorff_alpha_nominal(pares_tent)
    po_g1, alpha_g1 = krippendorff_alpha_nominal(pares_g1)
    po_g2, alpha_g2 = krippendorff_alpha_nominal(pares_g2)

    resumo: dict[str, Any] = {
        "n_tentativas": len(tents_ordenadas),
        "n_intervencoes": len(ids_ordenados),
        "metricas": {
            "classificacao_tentativa": {
                "rotulo": "Classificação da tentativa (por tentativa)",
                "n": len(tents_ordenadas),
                "concordancia_bruta": po_t,
                "alfa_krippendorff": None if math.isnan(alpha_t) else round(alpha_t, 4),
            },
            "grade1_deteccao": {
                "rotulo": "Grade 1 — Forma de detecção (por intervenção)",
                "n": len(ids_ordenados),
                "concordancia_bruta": po_g1,
                "alfa_krippendorff": None if math.isnan(alpha_g1) else round(alpha_g1, 4),
            },
            "grade2_natureza": {
                "rotulo": "Grade 2 — Natureza do problema (por intervenção)",
                "n": len(ids_ordenados),
                "concordancia_bruta": po_g2,
                "alfa_krippendorff": None if math.isnan(alpha_g2) else round(alpha_g2, 4),
            },
        },
    }

    # Exporta divergências deduplicando classificacao_tentativa no nível da tentativa
    divergencias: list[dict[str, str]] = []
    tentativas_ja_exportadas: set[str] = set()

    for id_int in ids_ordenados:
        d1, d2 = c1[id_int], c2[id_int]
        id_tent = d1["id_tentativa"]

        if (
            d1["classificacao_tentativa"] != d2["classificacao_tentativa"]
            and id_tent not in tentativas_ja_exportadas
        ):
            tentativas_ja_exportadas.add(id_tent)
            divergencias.append(
                {
                    "id_intervencao": id_int,
                    "id_tentativa": id_tent,
                    "bloco": d1.get("bloco", ""),
                    "tarefa": d1.get("tarefa", ""),
                    "variavel": "classificacao_tentativa",
                    "tema_c1": d1.get("tema", ""),
                    "tema_c2": d2.get("tema", ""),
                    "codigo_c1": d1["classificacao_tentativa"],
                    "codigo_c2": d2["classificacao_tentativa"],
                    "codigo_final_arbitrado": "",
                    "arbitro": "",
                    "justificativa_arbitragem": "",
                }
            )

        for coluna in ("grade1_deteccao", "grade2_natureza"):
            if d1[coluna] != d2[coluna]:
                divergencias.append(
                    {
                        "id_intervencao": id_int,
                        "id_tentativa": id_tent,
                        "bloco": d1.get("bloco", ""),
                        "tarefa": d1.get("tarefa", ""),
                        "variavel": coluna,
                        "tema_c1": d1.get("tema", ""),
                        "tema_c2": d2.get("tema", ""),
                        "codigo_c1": d1[coluna],
                        "codigo_c2": d2[coluna],
                        "codigo_final_arbitrado": "",
                        "arbitro": "",
                        "justificativa_arbitragem": "",
                    }
                )

    return resumo, divergencias


def gerar_relatorio(
    arq_c1: Path,
    arq_c2: Path,
    arq_divergencias: Path,
) -> None:
    c1 = carregar_csv(arq_c1)
    c2 = carregar_csv(arq_c2)
    resumo, divergencias = apurar_metricas_e_divergencias(c1, c2, arq_c1.name, arq_c2.name)

    print(f"Total de tentativas (unidades de contexto):    {resumo['n_tentativas']}")
    print(f"Total de intervenções (unidades de registro): {resumo['n_intervencoes']}")

    print("\n--- Resultados de Concordância ---")
    for dados_m in resumo["metricas"].values():
        po = dados_m["concordancia_bruta"]
        alpha = dados_m["alfa_krippendorff"]
        alpha_str = (
            "indefinido (variância zero — 100% na mesma categoria)"
            if alpha is None
            else f"{alpha:.4f}"
        )
        print(
            f"- {dados_m['rotulo']} (n={dados_m['n']}): "
            f"concordância bruta = {po * 100:.1f}% | Alfa de Krippendorff = {alpha_str}"
        )

    ids_ordenados = sorted(c1.keys())
    if any("bloco" in c1[i] and c1[i]["bloco"] for i in ids_ordenados):
        por_bloco = Counter(c1[i].get("bloco", "N/D") for i in ids_ordenados)
        print("\n--- Distribuição de Unidades por Bloco ---")
        for bloco, qtd in sorted(por_bloco.items()):
            print(f"  - {bloco}: {qtd} intervenção(ões)")

    # Preserva arbitragens já preenchidas caso o arquivo de divergências já exista
    arbitragens_existentes: dict[tuple[str, str], dict[str, str]] = {}
    if arq_divergencias.is_file():
        with arq_divergencias.open("r", encoding="utf-8-sig", newline="") as arq_ant:
            for ln in csv.DictReader(arq_ant):
                chave_ant = (
                    (ln.get("id_tentativa") if ln.get("variavel") == "classificacao_tentativa" else ln.get("id_intervencao")) or "",
                    (ln.get("variavel") or ""),
                )
                if chave_ant[0] and chave_ant[1]:
                    arbitragens_existentes[chave_ant] = {
                        "codigo_final_arbitrado": (ln.get("codigo_final_arbitrado") or "").strip(),
                        "arbitro": (ln.get("arbitro") or "").strip(),
                        "justificativa_arbitragem": (ln.get("justificativa_arbitragem") or "").strip(),
                    }

    for div in divergencias:
        ch_div = (
            div["id_tentativa"] if div["variavel"] == "classificacao_tentativa" else div["id_intervencao"],
            div["variavel"],
        )
        if ch_div in arbitragens_existentes:
            div.update(arbitragens_existentes[ch_div])

    arq_divergencias.parent.mkdir(parents=True, exist_ok=True)
    colunas_saida = [
        "id_intervencao",
        "id_tentativa",
        "bloco",
        "tarefa",
        "variavel",
        "tema_c1",
        "tema_c2",
        "codigo_c1",
        "codigo_c2",
        "codigo_final_arbitrado",
        "arbitro",
        "justificativa_arbitragem",
    ]
    with arq_divergencias.open("w", encoding="utf-8", newline="") as saida:
        escritor = csv.DictWriter(saida, fieldnames=colunas_saida, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(divergencias)

    arq_resumo_json = arq_divergencias.parent / "resumo_concordancia.json"
    resumo["total_divergencias"] = len(divergencias)
    arq_resumo_json.write_text(json.dumps(resumo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\nDivergências exportadas: {len(divergencias)} -> {arq_divergencias}")
    print(f"Resumo JSON salvo em:    {arq_resumo_json}")


if __name__ == "__main__":
    pasta_padrao = Path(__file__).resolve().parent
    if len(sys.argv) == 1:
        gerar_relatorio(
            pasta_padrao / "codificador_1.csv",
            pasta_padrao / "codificador_2.csv",
            pasta_padrao / "divergencias_para_arbitragem.csv",
        )
    elif len(sys.argv) == 4:
        gerar_relatorio(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        print(
            "Uso:\n"
            "  python pesquisa/codificacao/calcular_concordancia.py\n"
            "  python pesquisa/codificacao/calcular_concordancia.py "
            "<codificador_1.csv> <codificador_2.csv> <divergencias_saida.csv>"
        )
        sys.exit(1)
