"""Prepara uma cópia limpa e isolada do repositório para uma sessão do OpenCode.

Uso (a partir da raiz do repositório principal):
    python pesquisa/preparar_sessao.py --tarefa NOR --sessao 1 --destino ../sessoes_opencode
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

MAPA_BLOCOS: dict[str, str] = {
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

IGNORAR_NOMES = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".opencode",
    ".vscode",
    ".idea",
}


def auditar_isolamento(raiz_origem: Path) -> None:
    """Verifica ausência de AGENTS.md (local e global) e integridade de opencode.json."""
    if (raiz_origem / "AGENTS.md").exists():
        raise RuntimeError("Bloqueio de protocolo: AGENTS.md encontrado na raiz do projeto.")

    cfg_global = Path.home() / ".config" / "opencode" / "AGENTS.md"
    if cfg_global.exists():
        raise RuntimeError(
            f"Bloqueio de protocolo: arquivo global de instruções encontrado em {cfg_global}. "
            "Remova ou renomeie antes de iniciar a sessão."
        )

    arq_opencode = raiz_origem / "opencode.json"
    if not arq_opencode.is_file():
        raise RuntimeError("Bloqueio de protocolo: opencode.json ausente na raiz.")

    cfg = json.loads(arq_opencode.read_text(encoding="utf-8"))
    perm = cfg.get("permission", {})
    for chave in ("bash", "webfetch", "external_directory"):
        if perm.get(chave) != "deny":
            raise RuntimeError(
                f"Bloqueio de protocolo: opencode.json deve manter permission.{chave} == 'deny'."
            )


def copiar_arvore_limpa(
    raiz_origem: Path,
    pasta_sessao: Path,
    especificacao_reduzida: bool = False,
) -> None:
    """Copia apenas os arquivos do estado-base, sem corpus de sessões anteriores."""
    if pasta_sessao.exists():
        raise FileExistsError(
            f"A pasta de destino já existe ({pasta_sessao}). "
            "Use sempre um diretório inédito para garantir isolamento entre sessões."
        )

    def filtro_ignorar(diretorio: str, itens: list[str]) -> set[str]:
        rel = Path(diretorio).resolve().relative_to(raiz_origem.resolve())
        ignorados = {item for item in itens if item in IGNORAR_NOMES or item.endswith(".pyc")}

        # Nunca expor registros de sessões anteriores de pesquisa/corpus na cópia do agente
        if rel == Path("pesquisa") and "corpus" in itens:
            ignorados.add("corpus")

        # Na Extensão B do Plano de Contingência (especificação reduzida), omite spec/ e tests/
        if especificacao_reduzida and rel == Path("."):
            for pasta_extra in ("spec", "tests"):
                if pasta_extra in itens:
                    ignorados.add(pasta_extra)

        return ignorados

    shutil.copytree(raiz_origem, pasta_sessao, ignore=filtro_ignorar)

    git_bin = shutil.which("git")
    if git_bin:
        subprocess.run([git_bin, "init", "-q"], cwd=pasta_sessao, check=True)
        subprocess.run([git_bin, "add", "."], cwd=pasta_sessao, check=True)
        subprocess.run(
            [
                git_bin,
                "-c",
                "user.name=Protocolo TCC",
                "-c",
                "user.email=protocolo@local",
                "commit",
                "-q",
                "-m",
                "Estado inicial congelado da sessao",
            ],
            cwd=pasta_sessao,
            check=True,
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prepara cópia limpa para uma sessão isolada no OpenCode."
    )
    parser.add_argument("--tarefa", required=True, choices=sorted(MAPA_BLOCOS.keys()))
    parser.add_argument("--sessao", required=True, type=int, choices=range(1, 6))
    parser.add_argument(
        "--destino",
        required=True,
        help="Diretório externo onde a pasta da sessão será criada (ex.: ../sessoes_opencode)",
    )
    parser.add_argument(
        "--especificacao-reduzida",
        action="store_true",
        help="Omite spec/ e tests/ da cópia (exclusivo para Extensão B do Plano de Contingência).",
    )
    args = parser.parse_args()

    raiz = Path(__file__).resolve().parent.parent
    auditar_isolamento(raiz)

    id_sessao = f"{args.tarefa}-S{args.sessao:02d}"
    pasta_destino_base = Path(args.destino).resolve()
    if raiz in pasta_destino_base.parents or pasta_destino_base == raiz:
        print("Erro: --destino deve ficar FORA da árvore do repositório principal.", file=sys.stderr)
        return 1

    pasta_sessao = pasta_destino_base / id_sessao
    copiar_arvore_limpa(raiz, pasta_sessao, args.especificacao_reduzida)

    print(f"[OK] Cópia limpa preparada em: {pasta_sessao}")
    print(f"[OK] Bloco: {MAPA_BLOCOS[args.tarefa]} | Tarefa: {args.tarefa} | Sessão: S{args.sessao:02d}")
    if args.tarefa == "ENS":
        print("[PROMPT] Consulte: pesquisa/piloto/prompt_ENS.md")
    else:
        print(f"[PROMPT] Consulte: spec/contratos_e_prompts/{args.tarefa}.md")
    print(
        "[APÓS A RESPOSTA DO OPENCODE] Capture automaticamente sem executar o código gerado:\n"
        f"  python pesquisa/registrar_tentativa.py capturar --tarefa {args.tarefa} "
        f"--sessao {args.sessao} --tentativa 1 --copia {pasta_sessao} --responsavel \"<SeuNome>\""
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
