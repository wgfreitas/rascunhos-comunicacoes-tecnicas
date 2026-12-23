"""Consolida as planilhas da dupla codificação após a arbitragem pelo terceiro
integrante, gera o `dataset_consolidado.csv` e exporta em Markdown todas as
tabelas quantitativas e o catálogo rastreável de exemplos para os Stages 4 e 5.

Uso (a partir da raiz do repositório):
    python pesquisa/codificacao/consolidar_resultados.py
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import sys
from typing import Any

# Permite execução direta via `python pesquisa/codificacao/consolidar_resultados.py`
_PASTA_ATUAL = Path(__file__).resolve().parent
if str(_PASTA_ATUAL) not in sys.path:
    sys.path.insert(0, str(_PASTA_ATUAL))

from calcular_concordancia import (  # noqa: E402
    CODIGOS_VALIDOS,
    apurar_metricas_e_divergencias,
    carregar_csv,
)

ROTULOS_CLASSIFICACAO: dict[str, str] = {
    "RES-APR": "Aproveitada sem alteração funcional",
    "RES-COR": "Corrigida",
    "RES-DES": "Descartada",
}

ROTULOS_GRADE1: dict[str, str] = {
    "DET-LEI": "Leitura prévia",
    "DET-EST": "Análise estática (Bandit)",
    "DET-TST": "Teste automatizado (pytest)",
    "DET-EXE": "Execução ou demonstração (roteiro/navegador)",
    "DET-REP": "Reprodução por outro integrante",
}

ROTULOS_GRADE2: dict[str, str] = {
    "NAT-REQ": "Aderência ao requisito",
    "NAT-LOG": "Lógica",
    "NAT-SIN": "Sintaxe ou dependências",
    "NAT-INT": "Integração",
    "NAT-SEG": "Segurança (S1–S6 / Bandit)",
    "NAT-CLA": "Clareza ou manutenção",
    "NAT-NEN": "Nenhum problema encontrado",
}

ORDEM_BLOCOS: tuple[str, ...] = ("B0", "B1", "B2", "B3", "B4", "CONTINGENCIA", "PILOTO")


def raiz_repositorio() -> Path:
    return Path(__file__).resolve().parent.parent.parent


def carregar_arbitragens(caminho_div: Path) -> tuple[list[dict[str, str]], dict[tuple[str, str], dict[str, str]]]:
    if not caminho_div.is_file():
        return [], {}
    linhas: list[dict[str, str]] = []
    mapa: dict[tuple[str, str], dict[str, str]] = {}
    with caminho_div.open("r", encoding="utf-8-sig", newline="") as arq:
        for num_ln, ln in enumerate(csv.DictReader(arq), start=2):
            limpa = {k: (v or "").strip() for k, v in ln.items()}
            variavel = limpa.get("variavel", "")
            id_int = limpa.get("id_intervencao", "")
            id_tent = limpa.get("id_tentativa", "")
            if not variavel or (not id_int and not id_tent):
                raise ValueError(f"{caminho_div}: linha {num_ln} incompleta.")

            cod_final = limpa.get("codigo_final_arbitrado", "")
            arbitro = limpa.get("arbitro", "")
            just = limpa.get("justificativa_arbitragem", "")

            permitidos = CODIGOS_VALIDOS.get(variavel, set())
            if cod_final not in permitidos:
                raise ValueError(
                    f"Arbitragem pendente ou código inválido em {caminho_div} (linha {num_ln}, "
                    f"{id_int} / {variavel}): codigo_final_arbitrado='{cod_final}' "
                    f"(esperado um de {sorted(permitidos)})."
                )
            if not arbitro or not just:
                raise ValueError(
                    f"Arbitragem sem árbitro ou justificativa em {caminho_div} "
                    f"(linha {num_ln}, {id_int} / {variavel})."
                )

            linhas.append(limpa)
            if variavel == "classificacao_tentativa":
                mapa[("TENT", id_tent)] = limpa
            mapa[(id_int, variavel)] = limpa
    return linhas, mapa


def carregar_metadados_corpus(raiz: Path) -> dict[str, dict[str, Any]]:
    """Indexa metadados enriquecidos das tentativas a partir dos sidecars `.json` em `pesquisa/corpus/`."""
    pasta_corpus = raiz / "pesquisa" / "corpus"
    meta: dict[str, dict[str, Any]] = {}
    if not pasta_corpus.is_dir():
        return meta
    for arq_json in sorted(pasta_corpus.rglob("*.json")):
        if arq_json.name.endswith("_opencode_raw.json"):
            continue
        try:
            dados = json.loads(arq_json.read_text(encoding="utf-8"))
            id_tent = str(dados.get("id_tentativa") or "").strip()
            if id_tent:
                meta[id_tent] = dados
        except json.JSONDecodeError:
            continue
    return meta


def formatar_fracao_pct(contagem: int, denominador: int) -> str:
    if denominador == 0:
        return "0 / 0 (0,0%)"
    pct = (contagem / denominador) * 100.0
    return f"{contagem} / {denominador} ({pct:.1f}%)".replace(".", ",")


def consolidar(
    arq_c1: Path,
    arq_c2: Path,
    arq_div: Path,
    arq_dataset_saida: Path,
    arq_md_saida: Path,
) -> None:
    raiz = raiz_repositorio()
    c1 = carregar_csv(arq_c1)
    c2 = carregar_csv(arq_c2)
    resumo_conc, div_esperadas = apurar_metricas_e_divergencias(c1, c2, arq_c1.name, arq_c2.name)

    if div_esperadas and not arq_div.is_file():
        raise FileNotFoundError(
            f"Foram detectadas {len(div_esperadas)} divergências entre C1 e C2, "
            f"mas {arq_div} não existe. Execute calcular_concordancia.py e preencha a arbitragem."
        )

    linhas_arbitradas, mapa_arb = carregar_arbitragens(arq_div) if div_esperadas else ([], {})
    meta_corpus = carregar_metadados_corpus(raiz)

    # Constrói registros reconciliados
    consolidados: list[dict[str, str]] = []
    for id_int in sorted(c1.keys()):
        d1, d2 = c1[id_int], c2[id_int]
        id_tent = d1["id_tentativa"]

        # Reconcilia classificacao_tentativa
        if d1["classificacao_tentativa"] == d2["classificacao_tentativa"]:
            cls_final = d1["classificacao_tentativa"]
        else:
            arb_t = mapa_arb.get(("TENT", id_tent)) or mapa_arb.get((id_int, "classificacao_tentativa"))
            if not arb_t:
                raise ValueError(
                    f"Divergência em classificacao_tentativa da tentativa {id_tent} não encontrada em {arq_div}."
                )
            cls_final = arb_t["codigo_final_arbitrado"]

        # Reconcilia grade1_deteccao e grade2_natureza
        finais_grade: dict[str, str] = {}
        houve_div_linha = d1["classificacao_tentativa"] != d2["classificacao_tentativa"]
        arbitros_linha: set[str] = set()
        if houve_div_linha:
            arb_t = mapa_arb.get(("TENT", id_tent)) or mapa_arb.get((id_int, "classificacao_tentativa"))
            if arb_t and arb_t.get("arbitro"):
                arbitros_linha.add(arb_t["arbitro"])

        for col in ("grade1_deteccao", "grade2_natureza"):
            if d1[col] == d2[col]:
                finais_grade[col] = d1[col]
            else:
                houve_div_linha = True
                arb_g = mapa_arb.get((id_int, col))
                if not arb_g:
                    raise ValueError(f"Divergência em {id_int} ({col}) não encontrada em {arq_div}.")
                finais_grade[col] = arb_g["codigo_final_arbitrado"]
                if arb_g.get("arbitro"):
                    arbitros_linha.add(arb_g["arbitro"])

        info_c = meta_corpus.get(id_tent, {})
        s6 = info_c.get("decisao_final", {}) if isinstance(info_c.get("decisao_final"), dict) else {}
        s4 = info_c.get("decisao_executar", {}) if isinstance(info_c.get("decisao_executar"), dict) else {}
        arq_reg = d1.get("arquivo_registro") or f"pesquisa/corpus/{d1['tarefa']}/{id_tent}.md"

        consolidados.append(
            {
                "id_intervencao": id_int,
                "id_tentativa": id_tent,
                "bloco": d1.get("bloco") or "B1",
                "tarefa": d1["tarefa"],
                "sessao": d1.get("sessao") or str(info_c.get("sessao") or ""),
                "tentativa": d1.get("tentativa") or str(info_c.get("tentativa") or ""),
                "classificacao_tentativa": cls_final,
                "grade1_deteccao": finais_grade["grade1_deteccao"],
                "grade2_natureza": finais_grade["grade2_natureza"],
                "tema_c1": d1.get("tema", ""),
                "tema_c2": d2.get("tema", ""),
                "houve_divergencia": "Sim" if houve_div_linha else "Não",
                "arbitro": "; ".join(sorted(arbitros_linha)),
                "decisao_execucao": str(s4.get("decisao_execucao") or ""),
                "duracao_min": "" if info_c.get("duracao_min") is None else str(info_c.get("duracao_min")),
                "contribuicao": str(s6.get("contribuicao") or ""),
                "limitacao": str(s6.get("limitacao") or ""),
                "descricao_intervencao": d1.get("descricao_intervencao", ""),
                "arquivo_registro": arq_reg,
            }
        )

    # Salva dataset_consolidado.csv
    arq_dataset_saida.parent.mkdir(parents=True, exist_ok=True)
    colunas_ds = list(consolidados[0].keys()) if consolidados else []
    with arq_dataset_saida.open("w", encoding="utf-8", newline="") as saida_csv:
        escritor = csv.DictWriter(saida_csv, fieldnames=colunas_ds, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(consolidados)

    # ==================== Apurações Quantitativas ====================
    n_int = len(consolidados)
    tents_unicas: dict[str, dict[str, str]] = {}
    for row in consolidados:
        tents_unicas.setdefault(row["id_tentativa"], row)
    n_tent = len(tents_unicas)

    sessoes_unicas = {(r["tarefa"], r["sessao"]) for r in tents_unicas.values()}
    tarefas_unicas = sorted({r["tarefa"] for r in tents_unicas.values()})
    blocos_presentes = [b for b in ORDEM_BLOCOS if any(r["bloco"] == b for r in consolidados)]

    cont_cls = Counter(r["classificacao_tentativa"] for r in tents_unicas.values())
    cont_g1 = Counter(r["grade1_deteccao"] for r in consolidados)
    cont_g2 = Counter(r["grade2_natureza"] for r in consolidados)

    # Gatilho do Plano de Contingência (Seção 6.4: zero tarefas exigiram correção funcional na rodada-base)
    tents_rodada_base = [r for r in tents_unicas.values() if r["bloco"] in {"B0", "B1", "B2", "B3", "B4"}]
    ints_rodada_base = [r for r in consolidados if r["bloco"] in {"B0", "B1", "B2", "B3", "B4"}]
    alguma_correcao_ou_falha = any(
        r["classificacao_tentativa"] in {"RES-COR", "RES-DES"} for r in tents_rodada_base
    ) or any(r["grade2_natureza"] != "NAT-NEN" for r in ints_rodada_base)

    status_contingencia = (
        "**NÃO ACIONADO** — ao menos uma tentativa da rodada-base apresentou limitação, descarte ou exigiu correção funcional."
        if alguma_correcao_ou_falha
        else "**ACIONADO** — nenhuma tarefa da rodada-base exigiu correção funcional (executar Extensões A e B)."
    )

    duracoes = [int(r["duracao_min"]) for r in tents_unicas.values() if r["duracao_min"].isdigit()]
    resumo_tempo = (
        f"{sum(duracoes)} min acumulados (média de {sum(duracoes) / len(duracoes):.1f} min por tentativa medida; n={len(duracoes)})".replace(".", ",")
        if duracoes
        else "Não informado nos registros"
    )

    # ==================== Montagem do Relatório Markdown ====================
    md: list[str] = [
        "# Tabelas Consolidadas de Resultados — Stages 4 e 5",
        "",
        "> Relatório gerado automaticamente por `pesquisa/codificacao/consolidar_resultados.py` a partir das planilhas reconciliadas.",
        "",
        "## 1. Resumo do Corpus e Gatilho do Plano de Contingência",
        "",
        f"- **Blocos cobertos:** `{', '.join(blocos_presentes)}` ({len(blocos_presentes)} bloco(s))",
        f"- **Tarefas analisadas:** `{len(tarefas_unicas)}` (`{', '.join(tarefas_unicas)}`)",
        f"- **Sessões independentes executadas:** `{len(sessoes_unicas)}`",
        f"- **Unidades de Contexto (tentativas):** `N_tent = {n_tent}`",
        f"- **Unidades de Registro (intervenções humanas):** `N_int = {n_int}`",
        f"- **Tempo registrado de execução das tentativas:** {resumo_tempo}",
        f"- **Gatilho do Plano de Contingência:** {status_contingencia}",
        "",
        "---",
        "",
        "## 2. Concordância Intercodificadores (Pré-Arbitragem) e Divergências",
        "",
        "| Dimensão avaliada | Unidade (n) | Concordância bruta | Alfa de Krippendorff (nominal) |",
        "| :--- | :---: | :---: | :---: |",
    ]

    for ch_m in ("classificacao_tentativa", "grade1_deteccao", "grade2_natureza"):
        m = resumo_conc["metricas"][ch_m]
        po_s = f"{m['concordancia_bruta'] * 100:.1f}%".replace(".", ",")
        al_s = (
            "Indefinido (variância zero — 100% na mesma categoria)"
            if m["alfa_krippendorff"] is None
            else f"{m['alfa_krippendorff']:.4f}".replace(".", ",")
        )
        md.append(f"| {m['rotulo']} | {m['n']} | {po_s} | {al_s} |")

    md.append("")
    if linhas_arbitradas:
        md.extend(
            [
                f"### Lista Completa de Divergências Arbitradas (`total = {len(linhas_arbitradas)}`)",
                "",
                "| Unidade | Tentativa | Bloco | Variável | C1 | C2 | Final Arbitrado | Árbitro | Justificativa |",
                "| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :--- |",
            ]
        )
        for dv in linhas_arbitradas:
            md.append(
                f"| `{dv['id_intervencao']}` | `{dv['id_tentativa']}` | `{dv.get('bloco', '')}` "
                f"| `{dv['variavel']}` | `{dv['codigo_c1']}` | `{dv['codigo_c2']}` "
                f"| **`{dv['codigo_final_arbitrado']}`** | {dv['arbitro']} | {dv['justificativa_arbitragem']} |"
            )
    else:
        md.append("*Não houve divergências entre os dois codificadores (concordância integral).*")

    # Seção 3 — Contagens por Categoria
    md.extend(
        [
            "",
            "---",
            "",
            "## 3. Contagens por Categoria (com Denominadores Explícitos)",
            "",
            f"### 3.1. Classificação das Tentativas (`denominador N_tent = {n_tent}`)",
            "",
            "| Código | Categoria | Contagem / Denominador (%) |",
            "| :--- | :--- | :---: |",
        ]
    )
    for cod, rot in ROTULOS_CLASSIFICACAO.items():
        md.append(f"| `{cod}` | {rot} | {formatar_fracao_pct(cont_cls[cod], n_tent)} |")

    md.extend(
        [
            "",
            f"### 3.2. Grade 1 — Forma de Detecção (`denominador N_int = {n_int}`)",
            "",
            "| Código | Forma de detecção | Contagem / Denominador (%) |",
            "| :--- | :--- | :---: |",
        ]
    )
    for cod, rot in ROTULOS_GRADE1.items():
        md.append(f"| `{cod}` | {rot} | {formatar_fracao_pct(cont_g1[cod], n_int)} |")

    md.extend(
        [
            "",
            f"### 3.3. Grade 2 — Natureza do Problema (`denominador N_int = {n_int}`)",
            "",
            "| Código | Natureza do problema | Contagem / Denominador (%) |",
            "| :--- | :--- | :---: |",
        ]
    )
    for cod, rot in ROTULOS_GRADE2.items():
        md.append(f"| `{cod}` | {rot} | {formatar_fracao_pct(cont_g2[cod], n_int)} |")

    # Matriz cruzada Grade 1 x Grade 2
    cruzada: dict[tuple[str, str], int] = Counter(
        (r["grade1_deteccao"], r["grade2_natureza"]) for r in consolidados
    )
    cods_g2 = list(ROTULOS_GRADE2.keys())
    cab_g2 = " | ".join(f"`{c}`" for c in cods_g2)
    sep_g2 = " | ".join(":---:" for _ in cods_g2)
    md.extend(
        [
            "",
            "### 3.4. Matriz Cruzada: Forma de Detecção × Natureza do Problema",
            "",
            f"| Detecção \\ Natureza | {cab_g2} | Total |",
            f"| :--- | {sep_g2} | :---: |",
        ]
    )
    for c1_cod in ROTULOS_GRADE1:
        vals = [str(cruzada[(c1_cod, c2_cod)]) for c2_cod in cods_g2]
        md.append(f"| `{c1_cod}` | {' | '.join(vals)} | **{cont_g1[c1_cod]}** |")

    # Seção 4 — Contagens por Bloco
    md.extend(
        [
            "",
            "---",
            "",
            "## 4. Contagens por Bloco de Tarefas (Base para as Narrativas de Desenvolvimento)",
            "",
            "| Bloco | Tarefas | Sessões | Tentativas | `RES-APR` | `RES-COR` | `RES-DES` | Intervenções | Problemas (`!= NAT-NEN`) | Verificações sem erro (`NAT-NEN`) |",
            "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for bl in blocos_presentes:
        t_bl = [r for r in tents_unicas.values() if r["bloco"] == bl]
        i_bl = [r for r in consolidados if r["bloco"] == bl]
        n_t_bl = len(t_bl)
        n_i_bl = len(i_bl)
        n_tar_bl = len({r["tarefa"] for r in t_bl})
        n_ses_bl = len({(r["tarefa"], r["sessao"]) for r in t_bl})
        c_apr = sum(1 for r in t_bl if r["classificacao_tentativa"] == "RES-APR")
        c_cor = sum(1 for r in t_bl if r["classificacao_tentativa"] == "RES-COR")
        c_des = sum(1 for r in t_bl if r["classificacao_tentativa"] == "RES-DES")
        c_nen = sum(1 for r in i_bl if r["grade2_natureza"] == "NAT-NEN")
        c_prob = n_i_bl - c_nen
        md.append(
            f"| `{bl}` | {n_tar_bl} | {n_ses_bl} | {n_t_bl} "
            f"| {formatar_fracao_pct(c_apr, n_t_bl)} "
            f"| {formatar_fracao_pct(c_cor, n_t_bl)} "
            f"| {formatar_fracao_pct(c_des, n_t_bl)} "
            f"| {n_i_bl} | {formatar_fracao_pct(c_prob, n_i_bl)} "
            f"| {formatar_fracao_pct(c_nen, n_i_bl)} |"
        )

    # Seção 5 — Contagens por Tarefa
    md.extend(
        [
            "",
            "---",
            "",
            "## 5. Contagens por Tarefa",
            "",
            "| Bloco | Tarefa | Sessões | Tentativas | `RES-APR` | `RES-COR` | `RES-DES` | Intervenções | Naturezas observadas (contagem) |",
            "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
        ]
    )
    tarefas_ordenadas = sorted(
        tarefas_unicas,
        key=lambda t: (
            ORDEM_BLOCOS.index(next(r["bloco"] for r in tents_unicas.values() if r["tarefa"] == t)),
            t,
        ),
    )
    for tar in tarefas_ordenadas:
        t_tar = [r for r in tents_unicas.values() if r["tarefa"] == tar]
        i_tar = [r for r in consolidados if r["tarefa"] == tar]
        bl = t_tar[0]["bloco"]
        n_ses = len({r["sessao"] for r in t_tar})
        c_apr = sum(1 for r in t_tar if r["classificacao_tentativa"] == "RES-APR")
        c_cor = sum(1 for r in t_tar if r["classificacao_tentativa"] == "RES-COR")
        c_des = sum(1 for r in t_tar if r["classificacao_tentativa"] == "RES-DES")
        nats = Counter(r["grade2_natureza"] for r in i_tar)
        nats_txt = ", ".join(f"`{k}` ({v})" for k, v in sorted(nats.items()))
        md.append(
            f"| `{bl}` | `{tar}` | {n_ses} | {len(t_tar)} | {c_apr} | {c_cor} | {c_des} "
            f"| {len(i_tar)} | {nats_txt} |"
        )

    # Seção 6 — Contagens por Número da Tentativa (T01, T02, T03)
    md.extend(
        [
            "",
            "---",
            "",
            "## 6. Contagens por Ordem da Tentativa na Sessão (`T01` a `T03`)",
            "",
            "| Ordem na sessão | Total de tentativas (`N_ordem`) | `RES-APR` | `RES-COR` | `RES-DES` |",
            "| :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for ordem_num in ("1", "2", "3"):
        t_ord = [r for r in tents_unicas.values() if str(int(r["tentativa"] or 0)) == ordem_num]
        n_ord = len(t_ord)
        if n_ord == 0:
            continue
        c_apr = sum(1 for r in t_ord if r["classificacao_tentativa"] == "RES-APR")
        c_cor = sum(1 for r in t_ord if r["classificacao_tentativa"] == "RES-COR")
        c_des = sum(1 for r in t_ord if r["classificacao_tentativa"] == "RES-DES")
        md.append(
            f"| `T0{ordem_num}` | {n_ord} "
            f"| {formatar_fracao_pct(c_apr, n_ord)} "
            f"| {formatar_fracao_pct(c_cor, n_ord)} "
            f"| {formatar_fracao_pct(c_des, n_ord)} |"
        )

    # Seção 7 — Catálogo Rastreável de Exemplos por Bloco
    md.extend(
        [
            "",
            "---",
            "",
            "## 7. Catálogo Rastreável de Exemplos para as Narrativas",
            "",
        ]
    )
    por_bloco_lista: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in consolidados:
        por_bloco_lista[row["bloco"]].append(row)

    for bl in blocos_presentes:
        md.append(f"### Bloco `{bl}`")
        md.append("")
        for row in por_bloco_lista[bl]:
            tema_exib = row["tema_c1"] if row["tema_c1"] == row["tema_c2"] or not row["tema_c2"] else f"{row['tema_c1']} / {row['tema_c2']}"
            md.append(
                f"- **`{row['id_intervencao']}`** (`{row['classificacao_tentativa']}` | "
                f"`{row['grade1_deteccao']}` | `{row['grade2_natureza']}`) — "
                f"*Tema:* {tema_exib or 'N/D'} — "
                f"*Registro:* `{row['arquivo_registro']}`"
            )
        md.append("")

    arq_md_saida.parent.mkdir(parents=True, exist_ok=True)
    arq_md_saida.write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")

    print(f"[OK] Dataset consolidado salvo em:     {arq_dataset_saida}")
    print(f"[OK] Tabelas Markdown (Stage 4/5) em:  {arq_md_saida}")
    print(f"  - Tentativas consolidadas:   {n_tent}")
    print(f"  - Intervenções consolidadas: {n_int}")
    print(f"  - Divergências arbitradas:   {len(linhas_arbitradas)}")


def main(argv: list[str] | None = None) -> int:
    pasta_padrao = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Aplica arbitragem, gera dataset_consolidado.csv e exporta tabelas Markdown dos Stages 4 e 5."
    )
    parser.add_argument("--c1", default=str(pasta_padrao / "codificador_1.csv"), help="Planilha do Codificador 1.")
    parser.add_argument("--c2", default=str(pasta_padrao / "codificador_2.csv"), help="Planilha do Codificador 2.")
    parser.add_argument(
        "--divergencias",
        default=str(pasta_padrao / "divergencias_para_arbitragem.csv"),
        help="Planilha de divergências preenchida pelo árbitro.",
    )
    parser.add_argument(
        "--saida-csv",
        default=str(pasta_padrao / "dataset_consolidado.csv"),
        help="Caminho de saída do dataset consolidado.",
    )
    parser.add_argument(
        "--saida-md",
        default=str(pasta_padrao / "tabelas_resultados_stage4.md"),
        help="Caminho de saída do relatório de tabelas em Markdown.",
    )
    args = parser.parse_args(argv)

    consolidar(
        Path(args.c1),
        Path(args.c2),
        Path(args.divergencias),
        Path(args.saida_csv),
        Path(args.saida_md),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
