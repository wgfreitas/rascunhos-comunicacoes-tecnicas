"""Assistente CLI em duas etapas para automatizar o registro de tentativas no Stage 3
(e no Piloto do Stage 2) preservando a leitura prévia humana dupla (Critérios S1–S6)
antes de qualquer execução de código gerado.

Compatível com os esquemas de exportação JSON do OpenCode v2.6+ (e v1.x).

Fluxo operacional:
  Etapa 1 — Logo após a resposta do OpenCode na cópia limpa (NÃO executa código gerado):
      python pesquisa/registrar_tentativa.py capturar \
          --tarefa NOR --sessao 1 --tentativa 1 \
          --copia ../sessoes_opencode/NOR-S01 \
          --responsavel "Wagner"

  (Pausa obrigatória: Revisores 1 e 2 leem o diff salvo aplicando S1–S6)

  Etapa 2 — Registra decisão S1–S6, executa pytest/roteiro (só se EXECUTAR) e fecha a tentativa:
      python pesquisa/registrar_tentativa.py finalizar \
          --id NOR-S01-T01 \
          --copia ../sessoes_opencode/NOR-S01

  Reprocessar transcrição/metadados a partir do JSON bruto já salvo (sem perder revisão/testes):
      python pesquisa/registrar_tentativa.py reprocessar --id ENS-S01-T01

  Consulta de andamento do corpus:
      python pesquisa/registrar_tentativa.py listar
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import difflib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any

# Metadados oficiais das 26 tarefas + Piloto (ENS) + Contingência
ESPEC_TAREFAS: dict[str, dict[str, Any]] = {
    "INF-APP": {
        "bloco_curto": "B0",
        "bloco_rotulo": "B0-Infraestrutura",
        "arquivos_alvo": ["backend/app.py"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-INF-APP",
        "tem_python": True,
    },
    "INF-SCH": {
        "bloco_curto": "B0",
        "bloco_rotulo": "B0-Infraestrutura",
        "arquivos_alvo": ["backend/schemas.py"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-INF-SCH",
        "tem_python": True,
    },
    "INF-UI": {
        "bloco_curto": "B0",
        "bloco_rotulo": "B0-Infraestrutura",
        "arquivos_alvo": ["frontend/index.html", "frontend/styles.css", "frontend/api.js"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-INF-UI",
        "tem_python": False,
    },
    "NOR": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/validacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_validacao.py", "-k", "test_nor"],
        "tem_python": True,
    },
    "VAL": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/validacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_validacao.py", "-k", "test_val"],
        "tem_python": True,
    },
    "PRZ": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/validacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_validacao.py", "-k", "test_prz"],
        "tem_python": True,
    },
    "MSG": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/validacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_validacao.py", "-k", "test_msg"],
        "tem_python": True,
    },
    "CAR": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/composicao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_composicao.py", "-k", "test_car"],
        "tem_python": True,
    },
    "MAR": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/composicao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_composicao.py", "-k", "test_mar"],
        "tem_python": True,
    },
    "GER": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/composicao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_composicao.py", "-k", "test_ger"],
        "tem_python": True,
    },
    "PON": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/composicao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_composicao.py", "-k", "test_pon"],
        "tem_python": True,
    },
    "EXP": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/exportacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_exportacao.py", "-k", "test_exp"],
        "tem_python": True,
    },
    "MKD": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/exportacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_exportacao.py", "-k", "test_mkd"],
        "tem_python": True,
    },
    "HTM": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/exportacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_exportacao.py", "-k", "test_htm"],
        "tem_python": True,
    },
    "PDF": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/exportacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_exportacao.py", "-k", "test_pdf"],
        "tem_python": True,
    },
    "NOM": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/exportacao.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_exportacao.py", "-k", "test_nom"],
        "tem_python": True,
    },
    "API-END": {
        "bloco_curto": "B1",
        "bloco_rotulo": "B1-Backend",
        "arquivos_alvo": ["backend/rotas.py"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-API-END",
        "tem_python": True,
    },
    "UI-LAY": {
        "bloco_curto": "B2",
        "bloco_rotulo": "B2-Interface",
        "arquivos_alvo": ["frontend/index.html", "frontend/styles.css"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-UI-LAY",
        "tem_python": False,
    },
    "UI-FRM": {
        "bloco_curto": "B2",
        "bloco_rotulo": "B2-Interface",
        "arquivos_alvo": ["frontend/ui.js"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-UI-FRM",
        "tem_python": False,
    },
    "UI-PRV": {
        "bloco_curto": "B2",
        "bloco_rotulo": "B2-Interface",
        "arquivos_alvo": ["frontend/ui.js"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-UI-PRV",
        "tem_python": False,
    },
    "UI-EXP": {
        "bloco_curto": "B2",
        "bloco_rotulo": "B2-Interface",
        "arquivos_alvo": ["frontend/ui.js"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-UI-EXP",
        "tem_python": False,
    },
    "INT-GER": {
        "bloco_curto": "B3",
        "bloco_rotulo": "B3-Integracao",
        "arquivos_alvo": ["frontend/integracao.js"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-INT-GER",
        "tem_python": False,
    },
    "INT-DWN": {
        "bloco_curto": "B3",
        "bloco_rotulo": "B3-Integracao",
        "arquivos_alvo": ["frontend/integracao.js"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-INT-DWN",
        "tem_python": False,
    },
    "INT-SES": {
        "bloco_curto": "B3",
        "bloco_rotulo": "B3-Integracao",
        "arquivos_alvo": ["frontend/integracao.js"],
        "mecanismo": "roteiro",
        "roteiro_id": "RV-INT-SES",
        "tem_python": False,
    },
    "TST-API": {
        "bloco_curto": "B4",
        "bloco_rotulo": "B4-Testes",
        "arquivos_alvo": ["tests/test_api.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_api.py"],
        "tem_python": True,
    },
    "TST-E2E": {
        "bloco_curto": "B4",
        "bloco_rotulo": "B4-Testes",
        "arquivos_alvo": ["tests/test_e2e.py"],
        "mecanismo": "pytest",
        "pytest_args": ["tests/test_e2e.py"],
        "tem_python": True,
    },
    "ENS": {
        "bloco_curto": "PILOTO",
        "bloco_rotulo": "Piloto",
        "arquivos_alvo": ["pesquisa/piloto/ensaio.py"],
        "mecanismo": "pytest",
        "pytest_args": ["pesquisa/piloto/test_ensaio.py"],
        "tem_python": True,
    },
}

CRITERIOS_S: tuple[tuple[str, str], ...] = (
    ("S1", "Comandos do sistema, código dinâmico (`eval`/`exec`/`Function`) ou `pickle`"),
    ("S2", "Rede além de `localhost` (página ↔ API local) ou recurso/CDN externo"),
    ("S3", "Acesso a arquivos fora da pasta do projeto / `tmp_path`"),
    ("S4", "Pacote/biblioteca fora de `spec/pacotes_aprovados.md`"),
    ("S5", "Leitura de variáveis de ambiente, credenciais ou segredos embutidos"),
    ("S6", "Trecho não explicável / ofuscado / codificado"),
)

TIPOS_ACAO_VALIDOS: tuple[str, ...] = (
    "Verificar",
    "Esclarecer pedido",
    "Corrigir",
    "Reescrever",
    "Descartar",
    "Decidir alternativa",
)

PADROES_ALERTA_PRE_LEITURA: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    ("S1", "Possível comando/execução dinâmica", re.compile(r"\b(os\.system|subprocess\.|eval\s*\(|exec\s*\(|new\s+Function|pickle\.)")),
    ("S2", "Possível URL/recurso externo", re.compile(r"https?://(?!127\.0\.0\.1|localhost)", re.IGNORECASE)),
    ("S5", "Possível leitura de ambiente/credencial", re.compile(r"\b(os\.environ|os\.getenv|dotenv)\b")),
    ("DOM/XSS", "Uso de innerHTML (verificar contrato textContent)", re.compile(r"\.innerHTML\b")),
)


def raiz_repositorio() -> Path:
    return Path(__file__).resolve().parent.parent


def formatar_id_tentativa(tarefa: str, sessao: int, tentativa: int) -> str:
    return f"{tarefa}-S{sessao:02d}-T{tentativa:02d}"


def parsear_id_tentativa(id_tentativa: str) -> tuple[str, int, int]:
    m = re.fullmatch(r"([A-Z0-9-]+)-S(\d{2})-T(\d{2})", id_tentativa.strip().upper())
    if not m:
        raise ValueError(
            f"ID de tentativa inválido: '{id_tentativa}'. Use o formato <TAREFA>-S00-T00 (ex.: NOR-S01-T01)."
        )
    tarefa, s_str, t_str = m.group(1), m.group(2), m.group(3)
    if tarefa not in ESPEC_TAREFAS:
        raise ValueError(f"Tarefa desconhecida '{tarefa}'. Opções: {sorted(ESPEC_TAREFAS)}")
    return tarefa, int(s_str), int(t_str)


def obter_estado_git_principal(raiz: Path) -> str:
    git_bin = shutil.which("git")
    if not git_bin or not (raiz / ".git").exists():
        return "v0.0-stage2-congelado (pré-git-init)"
    res = subprocess.run(
        [git_bin, "describe", "--tags", "--always", "--dirty"],
        cwd=raiz,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode == 0 and res.stdout.strip():
        return res.stdout.strip()
    return "v0.0-stage2-congelado"


def extrair_prompt_congelado(raiz: Path, tarefa: str) -> str:
    arq = (
        raiz / "pesquisa" / "piloto" / "prompt_ENS.md"
        if tarefa == "ENS"
        else raiz / "spec" / "contratos_e_prompts" / f"{tarefa}.md"
    )
    if not arq.is_file():
        return ""
    conteudo = arq.read_text(encoding="utf-8")
    m = re.search(r"```text\s*\n(.*?)```", conteudo, flags=re.DOTALL)
    return m.group(1).strip() if m else conteudo.strip()


def converter_timestamp(valor: Any) -> datetime | None:
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        # OpenCode costuma gravar epoch em milissegundos
        seg = valor / 1000.0 if valor > 1e11 else float(valor)
        return datetime.fromtimestamp(seg, tz=timezone.utc).astimezone()
    if isinstance(valor, str) and valor.strip():
        texto = valor.strip().replace("Z", "+00:00")
        try:
            dt = datetime.fromisoformat(texto)
            return dt.astimezone() if dt.tzinfo else dt
        except ValueError:
            return None
    return None


def _normalizar_versao_opencode(versao_bruta: str) -> str:
    limpa = re.sub(r"^\s*opencode(?:\s+cli)?[\s:—-]*", "", versao_bruta or "", flags=re.IGNORECASE).strip()
    if not limpa:
        return ""
    if limpa[0].isdigit():
        return f"v{limpa}"
    return limpa


def obter_versao_opencode_cli() -> str:
    opencode_bin = shutil.which("opencode")
    if not opencode_bin:
        return "Não detectada (CLI ausente no PATH)"
    res = subprocess.run(
        [opencode_bin, "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    saida = (res.stdout or res.stderr or "").strip().splitlines()
    if not saida:
        return "Não identificada"
    return _normalizar_versao_opencode(saida[0]) or saida[0].strip()


def _extrair_diretorio_item_sessao(item: dict[str, Any]) -> str:
    """Extrai o diretório associado a uma sessão tanto no OpenCode v2.6+ quanto no v1.x."""
    candidatos: list[Any] = [
        item.get("directory"),
        item.get("cwd"),
    ]
    loc = item.get("location")
    if isinstance(loc, dict):
        candidatos.append(loc.get("directory"))
        candidatos.append(loc.get("cwd"))
    info = item.get("info")
    if isinstance(info, dict):
        candidatos.append(info.get("directory"))
        candidatos.append(info.get("cwd"))
        info_loc = info.get("location")
        if isinstance(info_loc, dict):
            candidatos.append(info_loc.get("directory"))
            candidatos.append(info_loc.get("cwd"))
    for c in candidatos:
        if isinstance(c, str) and c.strip():
            return c.strip()
    return ""


def exportar_sessao_opencode(
    copia_trabalho: Path,
    session_id: str | None,
    destino_json_bruto: Path,
) -> Path | None:
    """Exporta o JSON bruto da sessão do OpenCode redirecionando direto para arquivo."""
    opencode_bin = shutil.which("opencode")
    if not opencode_bin:
        return None

    sid = session_id
    if not sid:
        res_list = subprocess.run(
            [opencode_bin, "session", "list", "--format", "json"],
            cwd=copia_trabalho,
            capture_output=True,
            text=True,
            check=False,
        )
        if res_list.returncode == 0 and res_list.stdout.strip():
            try:
                bruto = json.loads(res_list.stdout)
                lista: list[Any] = []
                if isinstance(bruto, list):
                    lista = bruto
                elif isinstance(bruto, dict):
                    for chave_lista in ("sessions", "items", "data"):
                        if isinstance(bruto.get(chave_lista), list):
                            lista = bruto[chave_lista]
                            break

                if lista:
                    alvo_str = str(copia_trabalho.resolve())
                    filtradas: list[dict[str, Any]] = []
                    for item in lista:
                        if not isinstance(item, dict):
                            continue
                        dir_item = _extrair_diretorio_item_sessao(item)
                        if not dir_item:
                            continue
                        try:
                            dir_norm = str(Path(dir_item).resolve())
                        except OSError:
                            dir_norm = dir_item
                        if dir_norm == alvo_str or dir_item == alvo_str:
                            filtradas.append(item)

                    escolhida = filtradas[0] if filtradas else (lista[0] if isinstance(lista[0], dict) else {})
                    info_esc = escolhida.get("info") if isinstance(escolhida.get("info"), dict) else {}
                    sid = str(
                        escolhida.get("id")
                        or escolhida.get("sessionID")
                        or info_esc.get("id")
                        or ""
                    ).strip()
            except json.JSONDecodeError:
                sid = None

    if not sid:
        return None

    destino_json_bruto.parent.mkdir(parents=True, exist_ok=True)
    with destino_json_bruto.open("w", encoding="utf-8") as arq_saida:
        res_exp = subprocess.run(
            [opencode_bin, "session", "export", sid],
            cwd=copia_trabalho,
            stdout=arq_saida,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
        )
    if res_exp.returncode != 0 or not destino_json_bruto.is_file() or destino_json_bruto.stat().st_size == 0:
        if destino_json_bruto.exists():
            destino_json_bruto.unlink()
        return None
    return destino_json_bruto


def _extrair_provedor_e_modelo(container: dict[str, Any]) -> tuple[str, str]:
    """Extrai (provedor, modelo) de objetos de mensagem ou de sessão (OpenCode v2.6+ e v1.x)."""
    provedor = ""
    modelo = ""

    mod_obj = container.get("model")
    if isinstance(mod_obj, dict):
        provedor = str(mod_obj.get("providerID") or mod_obj.get("provider") or "").strip()
        modelo = str(
            mod_obj.get("id") or mod_obj.get("modelID") or mod_obj.get("model") or mod_obj.get("name") or ""
        ).strip()
    elif isinstance(mod_obj, str) and mod_obj.strip():
        texto_mod = mod_obj.strip()
        if "/" in texto_mod and not container.get("providerID"):
            p_cand, m_cand = texto_mod.split("/", 1)
            provedor = p_cand.strip()
            modelo = m_cand.strip()
        else:
            modelo = texto_mod

    if not provedor:
        provedor = str(container.get("providerID") or container.get("provider") or "").strip()
    if not modelo:
        mid = container.get("modelID")
        if isinstance(mid, str) and mid.strip():
            modelo = mid.strip()

    return provedor, modelo


def _relativizar_caminho(caminho: str, dir_sessao: str) -> str:
    if not caminho:
        return ""
    if dir_sessao:
        prefixo = dir_sessao.rstrip("/") + "/"
        if caminho.startswith(prefixo):
            return caminho[len(prefixo):]
    return caminho


def _extrair_resumo_saida_ferramenta(ferramenta: str, estado: dict[str, Any]) -> str:
    """Extrai resumo curto do retorno da ferramenta em `state.content` (OpenCode v2.6+)."""
    conteudos = estado.get("content")
    textos: list[str] = []
    if isinstance(conteudos, list):
        for item in conteudos:
            if isinstance(item, dict) and isinstance(item.get("text"), str) and item["text"].strip():
                textos.append(item["text"].strip())
            elif isinstance(item, str) and item.strip():
                textos.append(item.strip())
    elif isinstance(conteudos, str) and conteudos.strip():
        textos.append(conteudos.strip())
    elif isinstance(estado.get("output"), str) and estado["output"].strip():
        textos.append(estado["output"].strip())

    if not textos:
        return ""

    bruto = "\n".join(textos).strip()
    meta = estado.get("metadata") if isinstance(estado.get("metadata"), dict) else {}
    eh_erro = bool(meta.get("error")) or bruto.lower().startswith("error:")

    # Para leitura de arquivo (`read`), mantém apenas a 1ª linha-resumo sem despejar o arquivo inteiro
    if ferramenta.lower() == "read" and not eh_erro:
        primeira = bruto.splitlines()[0].strip()
        return primeira[:240]

    linhas = [ln.rstrip() for ln in bruto.splitlines() if ln.strip()]
    compacto = " | ".join(linhas[:3])
    if len(compacto) > 320:
        compacto = compacto[:317] + "..."
    return compacto


def _formatar_parte_mensagem(parte: dict[str, Any], dir_sessao: str = "") -> str:
    tipo = str(parte.get("type") or "").strip().lower()
    if tipo == "text":
        return str(parte.get("text") or "").strip()
    if tipo == "reasoning":
        txt = str(parte.get("text") or "").strip()
        return f"[Raciocínio do modelo]\n{txt}" if txt else ""
    if tipo in {"tool", "tool-invocation", "tool_use"}:
        ferramenta = str(parte.get("tool") or parte.get("name") or "tool").strip()
        estado = parte.get("state") if isinstance(parte.get("state"), dict) else {}
        status = str(estado.get("status") or parte.get("status") or "executada").strip()
        meta = estado.get("metadata") if isinstance(estado.get("metadata"), dict) else {}
        if meta.get("error") and "erro" not in status.lower():
            status = f"{status} (erro)"

        entrada = estado.get("input") if isinstance(estado.get("input"), dict) else (
            parte.get("input") if isinstance(parte.get("input"), dict) else {}
        )
        resumo_alvo = ""
        if isinstance(entrada, dict):
            caminho = str(entrada.get("filePath") or entrada.get("path") or entrada.get("file") or "").strip()
            comando = str(entrada.get("command") or entrada.get("code") or "").strip()
            if caminho:
                resumo_alvo = f" ({_relativizar_caminho(caminho, dir_sessao)})"
            elif comando:
                cmd_1l = " ".join(comando.splitlines()).strip()
                if len(cmd_1l) > 90:
                    cmd_1l = cmd_1l[:87] + "..."
                resumo_alvo = f" (`{cmd_1l}`)"

        cabecalho = f"[Ferramenta OpenCode: {ferramenta}{resumo_alvo} — status: {status}]"
        saida_curta = _extrair_resumo_saida_ferramenta(ferramenta, estado)
        if saida_curta:
            saida_limpa = _relativizar_caminho(saida_curta, dir_sessao)
            return f"{cabecalho}\n  -> {saida_limpa}"
        return cabecalho

    if "text" in parte and isinstance(parte["text"], str):
        return parte["text"].strip()
    return ""


def _classificar_papel_mensagem(msg: dict[str, Any], m_info: dict[str, Any]) -> str:
    bruto = str(
        m_info.get("role")
        or msg.get("role")
        or m_info.get("type")
        or msg.get("type")
        or ""
    ).strip().lower()
    if bruto in {"user", "human"}:
        return "user"
    if bruto in {"assistant", "model", "agent"}:
        return "assistant"
    if bruto:
        return bruto
    return "assistant"


def _extrair_blocos_texto_mensagem(
    msg: dict[str, Any],
    m_info: dict[str, Any],
    dir_sessao: str,
) -> list[str]:
    """Extrai partes textuais/ferramentas tanto de `parts` (v1.x) quanto de `content`/`text` (v2.6+)."""
    lista_partes: list[Any] = []
    for candidato in (msg.get("parts"), msg.get("content"), m_info.get("parts"), m_info.get("content")):
        if isinstance(candidato, list) and candidato:
            lista_partes = candidato
            break

    textos_msg: list[str] = []
    if lista_partes:
        for p in lista_partes:
            if isinstance(p, dict):
                trecho = _formatar_parte_mensagem(p, dir_sessao)
                if trecho:
                    textos_msg.append(trecho)
            elif isinstance(p, str) and p.strip():
                textos_msg.append(p.strip())
        if textos_msg:
            return textos_msg

    for campo_plano in (msg.get("text"), m_info.get("text"), msg.get("content"), m_info.get("content")):
        if isinstance(campo_plano, str) and campo_plano.strip():
            textos_msg.append(campo_plano.strip())
            break

    return textos_msg


def parsear_export_opencode(caminho_json: Path, indice_tentativa: int) -> dict[str, Any]:
    """Extrai metadados, prompt do turno N e transcrição formatada a partir do export JSON do OpenCode."""
    dados = json.loads(caminho_json.read_text(encoding="utf-8"))
    info_sessao = dados.get("info") if isinstance(dados.get("info"), dict) else dados
    mensagens = dados.get("messages") if isinstance(dados.get("messages"), list) else []

    versao_oc = _normalizar_versao_opencode(str(info_sessao.get("version") or ""))
    session_id = str(info_sessao.get("id") or "").strip()
    dir_sessao = _extrair_diretorio_item_sessao(info_sessao)

    # Agrupa mensagens em turnos iniciados por papel == "user"
    turnos: list[list[dict[str, Any]]] = []
    atual: list[dict[str, Any]] = []
    for msg in mensagens:
        if not isinstance(msg, dict):
            continue
        m_info = msg.get("info") if isinstance(msg.get("info"), dict) else msg
        papel = _classificar_papel_mensagem(msg, m_info)
        if papel == "user":
            if atual:
                turnos.append(atual)
            atual = [msg]
        else:
            if not atual:
                atual = [msg]
            else:
                atual.append(msg)
    if atual:
        turnos.append(atual)

    # Seleciona o turno correspondente à tentativa (1-indexado), ou o último disponível
    turno_alvo: list[dict[str, Any]] = []
    if turnos:
        idx = min(max(indice_tentativa - 1, 0), len(turnos) - 1)
        turno_alvo = turnos[idx]

    pedido_extraido = ""
    provedor = ""
    modelo = ""
    tempos: list[datetime] = []
    entradas_renderizadas: list[tuple[str, str]] = []

    for msg in turno_alvo:
        m_info = msg.get("info") if isinstance(msg.get("info"), dict) else msg
        papel = _classificar_papel_mensagem(msg, m_info)

        # Captura timestamps da mensagem (incluindo eventos finais como `idle`)
        t_obj = m_info.get("time") if isinstance(m_info.get("time"), dict) else msg.get("time")
        if isinstance(t_obj, dict):
            for chave_t in ("created", "firstToken", "streamed", "ran", "completed", "updated"):
                dt = converter_timestamp(t_obj.get(chave_t))
                if dt:
                    tempos.append(dt)
        else:
            for chave_t in ("createdAt", "timestamp", "time"):
                dt = converter_timestamp(m_info.get(chave_t) or msg.get(chave_t))
                if dt:
                    tempos.append(dt)

        # Ignora eventos de ciclo de vida sem conteúdo (ex.: type == "idle") na transcrição textual
        if papel not in {"user", "assistant"}:
            continue

        if papel == "assistant":
            p_msg, m_msg = _extrair_provedor_e_modelo(m_info)
            if not p_msg and not m_msg and m_info is not msg:
                p_msg, m_msg = _extrair_provedor_e_modelo(msg)
            provedor = provedor or p_msg
            modelo = modelo or m_msg

        textos_msg = _extrair_blocos_texto_mensagem(msg, m_info, dir_sessao)
        corpo_msg = "\n\n".join(textos_msg).strip()
        if papel == "user" and not pedido_extraido and corpo_msg:
            pedido_extraido = corpo_msg
        if corpo_msg:
            entradas_renderizadas.append((papel, corpo_msg))

    # Fallback para provedor e modelo registrados no cabeçalho `info` da sessão (OpenCode v2.6+)
    if not provedor or not modelo:
        p_ses, m_ses = _extrair_provedor_e_modelo(info_sessao)
        provedor = provedor or p_ses
        modelo = modelo or m_ses

    qtd_assistente = sum(1 for papel, _ in entradas_renderizadas if papel == "assistant")
    passo_assistente = 0
    blocos_transcricao: list[str] = []
    for papel, corpo_msg in entradas_renderizadas:
        if papel == "user":
            rotulo = "USUÁRIO"
        else:
            passo_assistente += 1
            rotulo = (
                f"ASSISTENTE (OPENCODE) — Etapa {passo_assistente}"
                if qtd_assistente > 1
                else "ASSISTENTE (OPENCODE)"
            )
        blocos_transcricao.append(f"--- [{rotulo}] ---\n{corpo_msg}")

    if not tempos and isinstance(info_sessao.get("time"), dict):
        for chave_t in ("created", "updated", "busy", "idle"):
            dt = converter_timestamp(info_sessao["time"].get(chave_t))
            if dt:
                tempos.append(dt)

    dt_inicio = min(tempos) if tempos else None
    dt_fim = max(tempos) if tempos else None
    duracao_min: int | None = None
    if dt_inicio and dt_fim:
        duracao_min = max(1, round((dt_fim - dt_inicio).total_seconds() / 60.0))

    return {
        "session_id": session_id,
        "versao_opencode": versao_oc,
        "provedor": provedor,
        "modelo": modelo,
        "data": dt_inicio.strftime("%Y-%m-%d") if dt_inicio else "",
        "hora_inicio": dt_inicio.strftime("%H:%M") if dt_inicio else "",
        "hora_fim": dt_fim.strftime("%H:%M") if dt_fim else "",
        "duracao_min": duracao_min,
        "pedido": pedido_extraido,
        "transcricao": "\n\n".join(blocos_transcricao).strip(),
        "total_turnos_sessao": len(turnos),
    }


def coletar_alteracoes_copia(
    raiz_principal: Path,
    copia_trabalho: Path,
) -> tuple[list[str], str, str]:
    """Retorna (arquivos_alterados, git_status_texto, diff_completo) na cópia de trabalho."""
    ignorados_partes = {".git", ".venv", "__pycache__", ".pytest_cache", ".opencode", ".vscode", ".idea"}
    git_bin = shutil.which("git")

    if git_bin and (copia_trabalho / ".git").exists():
        res_status = subprocess.run(
            [git_bin, "status", "--short"],
            cwd=copia_trabalho,
            capture_output=True,
            text=True,
            check=False,
        )
        status_linhas: list[str] = []
        arquivos_tocados: list[str] = []
        nao_rastreados: list[Path] = []

        for linha in res_status.stdout.splitlines():
            if not linha.strip():
                continue
            caminho_rel = linha[3:].strip().strip('"')
            if " -> " in caminho_rel:
                caminho_rel = caminho_rel.split(" -> ", 1)[1].strip()
            partes = set(Path(caminho_rel).parts)
            if partes & ignorados_partes or caminho_rel.endswith(".pyc"):
                continue
            status_linhas.append(linha)
            arquivos_tocados.append(caminho_rel)
            if linha.startswith("??"):
                arq_novo = copia_trabalho / caminho_rel
                if arq_novo.is_file():
                    nao_rastreados.append(arq_novo)

        res_diff = subprocess.run(
            [git_bin, "diff", "HEAD"],
            cwd=copia_trabalho,
            capture_output=True,
            text=True,
            check=False,
        )
        blocos_diff = [res_diff.stdout.rstrip()] if res_diff.stdout.strip() else []

        # Inclui diff unificado completo de arquivos novos não rastreados (ex.: tests/test_e2e.py)
        for arq_novo in sorted(nao_rastreados):
            rel_str = arq_novo.relative_to(copia_trabalho).as_posix()
            linhas_novas = arq_novo.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
            diff_novo = "".join(
                difflib.unified_diff(
                    [],
                    linhas_novas,
                    fromfile="/dev/null",
                    tofile=f"b/{rel_str}",
                )
            )
            if diff_novo.strip():
                blocos_diff.append(diff_novo.rstrip())

        return (
            sorted(set(arquivos_tocados)),
            "\n".join(status_linhas),
            "\n\n".join(blocos_diff).strip(),
        )

    # Fallback puro em Python caso o diretório de trabalho não possua .git inicializado
    arquivos_tocados = []
    status_linhas = []
    blocos_diff = []

    for arq_copia in sorted(copia_trabalho.rglob("*")):
        if not arq_copia.is_file():
            continue
        rel = arq_copia.relative_to(copia_trabalho)
        if set(rel.parts) & ignorados_partes or rel.name.endswith(".pyc"):
            continue
        rel_str = rel.as_posix()
        arq_orig = raiz_principal / rel
        if not arq_orig.is_file():
            arquivos_tocados.append(rel_str)
            status_linhas.append(f"?? {rel_str}")
            linhas_novas = arq_copia.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
            blocos_diff.append(
                "".join(difflib.unified_diff([], linhas_novas, fromfile="/dev/null", tofile=f"b/{rel_str}")).rstrip()
            )
        elif arq_copia.read_bytes() != arq_orig.read_bytes():
            arquivos_tocados.append(rel_str)
            status_linhas.append(f" M {rel_str}")
            linhas_orig = arq_orig.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
            linhas_novas = arq_copia.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
            blocos_diff.append(
                "".join(
                    difflib.unified_diff(linhas_orig, linhas_novas, fromfile=f"a/{rel_str}", tofile=f"b/{rel_str}")
                ).rstrip()
            )

    return arquivos_tocados, "\n".join(status_linhas), "\n\n".join(blocos_diff).strip()


def auditar_estatico_bandit(copia_trabalho: Path, executar_bandit: bool) -> dict[str, Any]:
    """Executa análise puramente estática (AST) via Bandit sem executar código da cópia."""
    if not executar_bandit:
        return {
            "status": "na_web",
            "rotulo": "[ ] 0 alertas M/A  [ ] Alerta  [x] N/A (Web)",
            "saida": "Tarefa puramente HTML/CSS/JS; verificação S1–S6 conduzida por leitura prévia dupla.",
        }

    alvos = [
        p
        for p in ("backend", "tests", "pesquisa/piloto")
        if (copia_trabalho / p).exists()
    ]
    res = subprocess.run(
        [sys.executable, "-m", "bandit", "-r", *alvos, "-ll"],
        cwd=copia_trabalho,
        capture_output=True,
        text=True,
        check=False,
    )
    saida_completa = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
    if "No module named bandit" in saida_completa:
        return {
            "status": "indisponivel",
            "rotulo": "[ ] 0 alertas M/A  [ ] Alerta  [ ] N/A (Web)",
            "saida": "Módulo bandit não encontrado no interpretador atual; execute no .venv antes de finalizar.",
        }

    if res.returncode == 0:
        return {
            "status": "ok",
            "rotulo": "[x] 0 alertas M/A  [ ] Alerta  [ ] N/A (Web)",
            "saida": "0 alertas de severidade Média ou Alta.",
        }
    return {
        "status": "alerta",
        "rotulo": "[ ] 0 alertas M/A  [x] Alerta  [ ] N/A (Web)",
        "saida": saida_completa[:2000],
    }


def detectar_alertas_pre_leitura(diff_texto: str) -> list[str]:
    """Varre apenas linhas adicionadas no diff em busca de padrões de atenção S1–S6."""
    linhas_adicionadas = [
        ln[1:]
        for ln in diff_texto.splitlines()
        if ln.startswith("+") and not ln.startswith("+++")
    ]
    corpo_novo = "\n".join(linhas_adicionadas)
    avisos: list[str] = []
    for codigo, descricao, padrao in PADROES_ALERTA_PRE_LEITURA:
        encontrados = padrao.findall(corpo_novo)
        if encontrados:
            amostra = ", ".join(sorted({str(x) for x in encontrados})[:3])
            avisos.append(f"[{codigo}] {descricao}: {amostra}")
    return avisos


def carregar_itens_roteiro(raiz: Path, roteiro_id: str) -> list[tuple[str, str]]:
    """Extrai os itens `(codigo_item, descricao)` de `spec/roteiros_verificacao.md`."""
    arq = raiz / "spec" / "roteiros_verificacao.md"
    if not arq.is_file():
        return []
    linhas = arq.read_text(encoding="utf-8").splitlines()
    capturando = False
    itens: list[tuple[str, str]] = []
    padrao_item = re.compile(r"^- \[[ xX]\] \*\*([A-Z0-9-]+):\*\*\s*(.+)$")

    for ln in linhas:
        if ln.startswith("### ") and f"`{roteiro_id}`" in ln:
            capturando = True
            continue
        if capturando and (ln.startswith("### ") or ln.startswith("## ")):
            break
        if capturando:
            m = padrao_item.match(ln.strip())
            if m:
                itens.append((m.group(1).strip(), m.group(2).strip()))
    return itens


def executar_pytest_tarefa(copia_trabalho: Path, pytest_args: list[str]) -> dict[str, Any]:
    """Executa o pytest apenas após autorização explícita dos revisores na etapa finalizar."""
    res = subprocess.run(
        [sys.executable, "-m", "pytest", *pytest_args],
        cwd=copia_trabalho,
        capture_output=True,
        text=True,
        check=False,
    )
    saida = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
    m_pass = re.search(r"(\d+)\s+passed", saida)
    m_fail = re.search(r"(\d+)\s+failed", saida)
    m_err = re.search(r"(\d+)\s+error", saida)

    qtd_pass = int(m_pass.group(1)) if m_pass else 0
    qtd_fail = (int(m_fail.group(1)) if m_fail else 0) + (int(m_err.group(1)) if m_err else 0)
    total = qtd_pass + qtd_fail

    if res.returncode == 0 and total > 0:
        resumo = f"Passou ({qtd_pass}/{total})"
        aprovado = True
    elif res.returncode == 0:
        resumo = "Passou"
        aprovado = True
    else:
        resumo = f"Falhou ({qtd_fail}/{total})" if total > 0 else f"Falhou (código {res.returncode})"
        aprovado = False

    return {
        "aprovado": aprovado,
        "resumo": resumo,
        "qtd_pass": qtd_pass,
        "qtd_fail": qtd_fail,
        "total": total,
        "saida": saida,
    }


def renderizar_markdown_registro(reg: dict[str, Any]) -> str:
    """Gera o arquivo `<ID_TENTATIVA>.md` seguindo `pesquisa/template_registro_tentativa.md`."""
    chk = reg["checklist_isolamento"]
    mark = lambda ok: "x" if ok else " "

    dur_txt = f"{reg['duracao_min']} min" if reg.get("duracao_min") is not None else "__ min"
    ini_txt = reg.get("hora_inicio") or "HH:MM"
    fim_txt = reg.get("hora_fim") or "HH:MM"

    versao_oc_limpa = _normalizar_versao_opencode(str(reg.get("versao_opencode") or "")) or str(
        reg.get("versao_opencode") or "Não identificada"
    )

    # Seção 4 — Tabela S1–S6 + Bandit
    s4 = reg["decisao_executar"]
    linhas_criterios: list[str] = []
    for cod_s, desc_s in CRITERIOS_S:
        est = s4["criterios_s"].get(cod_s, {"status": "PENDENTE", "obs": ""})
        if est["status"] == "OK":
            cel = "`[x] OK  [ ] Bloqueado`"
        elif est["status"] == "BLOQUEADO":
            cel = "`[ ] OK  [x] Bloqueado`"
        else:
            cel = "`[ ] OK  [ ] Bloqueado`"
        obs = str(est.get("obs") or "").replace("|", "/")
        linhas_criterios.append(f"| **{cod_s}** — {desc_s} | {cel} | {obs} |")

    bandit_info = s4["bandit"]
    obs_bandit = (
        bandit_info["saida"].splitlines()[0].replace("|", "/")
        if bandit_info.get("saida")
        else ""
    )
    linhas_criterios.append(
        f"| **Bandit** (`bandit -r backend/ tests/ -ll`) *(N/A se tarefa puramente HTML/CSS/JS)* "
        f"| `{bandit_info['rotulo']}` | {obs_bandit} |"
    )
    tabela_s = "\n".join(linhas_criterios)

    # Seção 5 — Verificação
    s5 = reg["verificacao"]
    eh_pytest = s5["mecanismo"] == "pytest"
    mec_txt = (
        "`[x] pytest` | `[ ] Roteiro de verificação (spec/roteiros_verificacao.md)`"
        if eh_pytest
        else "`[ ] pytest` | `[x] Roteiro de verificação (spec/roteiros_verificacao.md)`"
    )

    # Seção 6 — Classificação preliminar
    s6 = reg["decisao_final"]
    cls = s6.get("classificacao_preliminar") or ""
    cls_txt = (
        f"`[{'x' if cls == 'RES-APR' else ' '}] RES-APR (Aproveitada sem alteração funcional)` | "
        f"`[{'x' if cls == 'RES-COR' else ' '}] RES-COR (Corrigida)` | "
        f"`[{'x' if cls == 'RES-DES' else ' '}] RES-DES (Descartada)`"
    )

    # Seção 7 — Intervenções humanas
    intervencoes = reg.get("intervencoes") or []
    linhas_int: list[str] = []
    if intervencoes:
        for item in intervencoes:
            linhas_int.append(
                f"| `{item['id_intervencao']}` | {item['autoria'].replace('|', '/')} "
                f"| {item['tipo_acao'].replace('|', '/')} "
                f"| {item['descricao'].replace('|', '/')} "
                f"| {item['versao'].replace('|', '/')} |"
            )
    else:
        linhas_int.append(
            f"| `{reg['id_tentativa']}-I01` | `<Pendente finalizar>` | `<Pendente>` | `<Pendente>` | `<Pendente>` |"
        )
    tabela_int = "\n".join(linhas_int)

    status_bloco_diff = reg["alteracoes_arquivos"]["git_status"] or "(nenhum arquivo modificado)"
    corpo_diff = reg["alteracoes_arquivos"]["git_diff"] or "(sem diferenças registradas)"
    bloco_diff_completo = f"# git status --short\n{status_bloco_diff}\n\n{corpo_diff}"

    return f"""# Registro de Tentativa — `{reg['id_tentativa']}`

- **Status do registro automatizado:** `{reg['status_registro']}`

## 1. Identificação e Controle de Protocolo

- **ID da tentativa:** `{reg['id_tentativa']}`
- **Bloco:** `{reg['bloco_rotulo']}`
- **Tarefa:** `{reg['tarefa']}`
- **Sessão (`1` a `5`, ou `1` a `3` conforme decisão pós-piloto):** `{reg['sessao']}`
- **Tentativa na sessão (`1` a `3`):** `{reg['tentativa']}`
- **Integrante responsável:** `{reg['integrante_responsavel']}`
- **Data:** `{reg['data']}`
- **Tempo da tentativa:** início `{ini_txt}` | fim `{fim_txt}` | duração `{dur_txt}`
- **Ferramenta e versão:** `OpenCode — {versao_oc_limpa}`
- **Provedor de acesso:** `{reg['provedor_acesso']}`
- **Modelo selecionado / informado pela ferramenta:** `{reg['modelo_informado']}`
- **ID da sessão no OpenCode:** `{reg.get('opencode_session_id') or 'Não informado'}`
- **Estado do repositório no início da sessão (commit/tag base):** `{reg['estado_repositorio_inicio']}`

**Checklist de integridade e isolamento da sessão:**
- [{mark(chk['copia_limpa'])}] Sessão nova do OpenCode aberta em **cópia limpa do repositório** (`pesquisa/preparar_sessao.py`)
- [{mark(chk['sem_agents_md'])}] Ausência confirmada de `AGENTS.md` (na cópia de trabalho e na configuração global do usuário)
- [{mark(chk['sem_mcp_plugins'])}] Ausência confirmada de servidores MCP, plugins e skills ativos
- [{mark(chk['opencode_json_intacto'])}] Arquivo `opencode.json` intacto (`edit: allow`, `bash: deny`, `webfetch: deny`, `external_directory: deny`)
- [{mark(chk['homogeneidade_sessao'])}] Mesmo dia, mesma versão do OpenCode, mesmo provedor e mesmo modelo das demais sessões desta tarefa
- [{mark(chk['apenas_dados_ficticios'])}] Apenas dados fictícios na cópia de trabalho (sem credenciais nem dados institucionais)

---

## 2. Pedido e Contexto Fornecido

- **Origem do pedido:** `{reg['origem_pedido']}`
- **Arquivos-alvo esperados:** `{', '.join(reg['arquivos_alvo_esperados'])}`
- **Estado/contexto inicial da cópia de trabalho:** `{reg['contexto_inicial']}`

```text
{reg['pedido_enviado']}
```

---

## 3. Resposta Original da GenAI (Transcrição e Alterações nos Arquivos)

### 3.1. Transcrição integral da sessão no OpenCode

````text
{reg['transcricao_sessao']}
````

### 3.2. Arquivos modificados (`git status --short` e `git diff` completo)

````diff
{bloco_diff_completo}
````

---

## 4. Decisão de Executar (Leitura Prévia e Segurança)

- **Revisor 1:** `{s4['revisor_1']}`
- **Revisor 2:** `{s4['revisor_2']}`
- **Leitura prévia integral do `git diff` concluída antes de qualquer execução?** `{s4['leitura_previa_concluida']}`
- **O agente modificou apenas o(s) arquivo(s)-alvo permitido(s) pela tarefa?** `{s4['escopo_arquivos_respeitado']}`

| Critério | Resultado | Observação / Trecho acionado |
| --- | --- | --- |
{tabela_s}

- **Decisão de execução:** `{s4['decisao_execucao']}`
- **Justificativa (obrigatória se houver bloqueio ou exceção formal ao Bandit):** `{s4['justificativa_execucao']}`

---

## 5. Resultado da Verificação (Testes Automatizados ou Roteiro)

- **Mecanismo principal da tarefa:** {mec_txt}
- **Resultado no `pytest` (quando aplicável):** `{s5['resultado_pytest']}`
- **Resultado no Roteiro `{s5.get('roteiro_id') or 'RV-N/A'}` (quando aplicável):** `{s5['resultado_roteiro']}`

```text
{s5['detalhes_verificacao']}
```

- **Trabalho de verificação realizado (preencher SEMPRE, mesmo sem erro):** `{s5['trabalho_verificacao']}`

---

## 6. Decisão Final sobre a Tentativa

- **Classificação preliminar da tentativa:** {cls_txt}
- **Ligação com contribuição/limitação:**
  - *Contribuição observada:* `{s6['contribuicao']}`
  - *Limitação observada:* `{s6['limitacao']}`
- **Justificativa da decisão:** `{s6['justificativa_decisao']}`
- **Commit / versão no Git (se incorporada ao ramo principal para compor a v0.1):** `{s6['commit_versao']}`

---

## 7. Intervenções Humanas (Unidades de Registro para Análise de Conteúdo)

| ID da Intervenção | Autoria | Tipo de ação | Descrição objetiva do ocorrido / Motivo | Versão (antes → depois) |
| --- | --- | --- | --- | --- |
{tabela_int}
"""


def salvar_par_registro(raiz: Path, reg: dict[str, Any]) -> tuple[Path, Path]:
    pasta = raiz / "pesquisa" / "corpus" / reg["tarefa"]
    pasta.mkdir(parents=True, exist_ok=True)
    arq_json = pasta / f"{reg['id_tentativa']}.json"
    arq_md = pasta / f"{reg['id_tentativa']}.md"

    arq_json.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    arq_md.write_text(renderizar_markdown_registro(reg), encoding="utf-8")
    return arq_md, arq_json


def _perguntar(prompt: str, padrao: str = "") -> str:
    sufixo = f" [{padrao}]" if padrao else ""
    resp = input(f"{prompt}{sufixo}: ").strip()
    return resp if resp else padrao


def comando_capturar(args: argparse.Namespace) -> int:
    raiz = raiz_repositorio()
    copia = Path(args.copia).resolve()
    if not copia.is_dir():
        print(f"Erro: cópia de trabalho não encontrada em {copia}", file=sys.stderr)
        return 1

    tarefa = args.tarefa.upper()
    espec = ESPEC_TAREFAS[tarefa]
    id_tent = formatar_id_tentativa(tarefa, args.sessao, args.tentativa)
    pasta_corpus = raiz / "pesquisa" / "corpus" / tarefa
    pasta_corpus.mkdir(parents=True, exist_ok=True)

    # 1. Auditoria de isolamento na cópia
    sem_agents_local = not (copia / "AGENTS.md").exists() and not (copia / "CLAUDE.md").exists()
    sem_agents_global = not (Path.home() / ".config" / "opencode" / "AGENTS.md").exists()
    opencode_intacto = False
    sem_mcp_plugins = False
    modelo_cfg = "deepseek-v4-1-flash"

    arq_oc = copia / "opencode.json"
    if arq_oc.is_file():
        try:
            cfg = json.loads(arq_oc.read_text(encoding="utf-8"))
            perm = cfg.get("permission", {})
            opencode_intacto = (
                perm.get("edit") == "allow"
                and perm.get("bash") == "deny"
                and perm.get("webfetch") == "deny"
                and perm.get("external_directory") == "deny"
            )
            sem_mcp_plugins = (
                cfg.get("instructions") == []
                and cfg.get("plugin") == []
                and cfg.get("mcp") == {}
            )
            if cfg.get("model"):
                modelo_cfg = str(cfg["model"])
        except json.JSONDecodeError:
            opencode_intacto = False

    # 2. Captura de sessão do OpenCode (via JSON explícito, CLI ou transcrição em arquivo)
    meta_oc: dict[str, Any] = {}
    arq_export_alvo: Path | None = None
    if args.export_json:
        arq_export_alvo = Path(args.export_json).resolve()
        if not arq_export_alvo.is_file():
            print(f"Erro: arquivo --export-json não encontrado: {arq_export_alvo}", file=sys.stderr)
            return 1
    else:
        destino_bruto = pasta_corpus / f"{id_tent}_opencode_raw.json"
        arq_export_alvo = exportar_sessao_opencode(copia, args.session_id, destino_bruto)

    if arq_export_alvo and arq_export_alvo.is_file():
        try:
            meta_oc = parsear_export_opencode(arq_export_alvo, args.tentativa)
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            print(f"[AVISO] Falha ao interpretar JSON da sessão OpenCode ({exc}); usando fallbacks.", file=sys.stderr)

    transcricao_texto = meta_oc.get("transcricao") or ""
    if args.transcricao_arq:
        transcricao_texto = Path(args.transcricao_arq).read_text(encoding="utf-8").strip()
    if not transcricao_texto:
        transcricao_texto = (
            "[Transcrição automática não capturada via CLI — cole aqui a saída da sessão "
            "ou reexecute com --export-json / --transcricao-arq]"
        )

    pedido_texto = args.pedido or ""
    if args.pedido_arq:
        pedido_texto = Path(args.pedido_arq).read_text(encoding="utf-8").strip()
    if not pedido_texto:
        pedido_texto = meta_oc.get("pedido") or ""
    if not pedido_texto and args.tentativa == 1:
        pedido_texto = extrair_prompt_congelado(raiz, tarefa)
    if not pedido_texto:
        pedido_texto = "[Descrever pedido de correção enviado nesta tentativa]"

    agora = datetime.now().astimezone()
    data_str = args.data or meta_oc.get("data") or agora.strftime("%Y-%m-%d")
    hora_ini = args.inicio or meta_oc.get("hora_inicio") or ""
    hora_fim = args.fim or meta_oc.get("hora_fim") or agora.strftime("%H:%M")
    duracao = args.duracao if args.duracao is not None else meta_oc.get("duracao_min")

    versao_oc = _normalizar_versao_opencode(
        args.versao_opencode or meta_oc.get("versao_opencode") or ""
    ) or obter_versao_opencode_cli()
    provedor = args.provedor or meta_oc.get("provedor") or "DeepSeek / Provedor configurado no OpenCode"
    modelo = args.modelo or meta_oc.get("modelo") or modelo_cfg

    # 3. Coleta de alterações nos arquivos da cópia
    arquivos_mod, git_status_txt, git_diff_txt = coletar_alteracoes_copia(raiz, copia)
    alvos_permitidos = set(espec["arquivos_alvo"])
    fora_escopo = [a for a in arquivos_mod if a not in alvos_permitidos]
    if not arquivos_mod:
        escopo_txt = "Não — nenhum arquivo foi modificado na cópia de trabalho"
    elif not fora_escopo:
        escopo_txt = f"Sim ({', '.join(arquivos_mod)})"
    else:
        escopo_txt = f"Não — modificou arquivo(s) fora do alvo permitido: {', '.join(fora_escopo)}"

    # 4. Análise puramente estática (Bandit + pré-varredura textual do diff)
    tem_py_modificado = espec["tem_python"] or any(a.endswith(".py") for a in arquivos_mod)
    bandit_res = auditar_estatico_bandit(copia, tem_py_modificado)
    alertas_pre = detectar_alertas_pre_leitura(git_diff_txt)

    origem_padrao = (
        (
            "Prompt congelado em pesquisa/piloto/prompt_ENS.md (Tentativa 1)"
            if tarefa == "ENS"
            else f"Prompt congelado em spec/contratos_e_prompts/{tarefa}.md (Tentativa 1)"
        )
        if args.tentativa == 1
        else f"Descrição factual da falha observada na Tentativa {args.tentativa - 1}"
    )

    estado_git = args.estado_base or obter_estado_git_principal(raiz)
    registro: dict[str, Any] = {
        "id_tentativa": id_tent,
        "status_registro": "AGUARDANDO_REVISAO_HUMANA",
        "bloco_curto": espec["bloco_curto"],
        "bloco_rotulo": espec["bloco_rotulo"],
        "tarefa": tarefa,
        "sessao": args.sessao,
        "tentativa": args.tentativa,
        "integrante_responsavel": args.responsavel,
        "data": data_str,
        "hora_inicio": hora_ini,
        "hora_fim": hora_fim,
        "duracao_min": duracao,
        "versao_opencode": versao_oc,
        "provedor_acesso": provedor,
        "modelo_informado": modelo,
        "opencode_session_id": args.session_id or meta_oc.get("session_id") or "",
        "estado_repositorio_inicio": estado_git,
        "checklist_isolamento": {
            "copia_limpa": raiz not in copia.parents and copia != raiz,
            "sem_agents_md": sem_agents_local and sem_agents_global,
            "sem_mcp_plugins": sem_mcp_plugins,
            "opencode_json_intacto": opencode_intacto,
            "homogeneidade_sessao": True,
            "apenas_dados_ficticios": True,
        },
        "origem_pedido": origem_padrao,
        "arquivos_alvo_esperados": espec["arquivos_alvo"],
        "contexto_inicial": args.contexto or f"Cópia limpa gerada a partir de {estado_git}",
        "pedido_enviado": pedido_texto,
        "transcricao_sessao": transcricao_texto,
        "alteracoes_arquivos": {
            "arquivos_modificados": arquivos_mod,
            "arquivos_fora_escopo": fora_escopo,
            "git_status": git_status_txt,
            "git_diff": git_diff_txt,
        },
        "alertas_estaticos_pre_leitura": alertas_pre,
        "decisao_executar": {
            "revisor_1": "<Pendente revisão humana>",
            "revisor_2": "<Pendente revisão humana>",
            "leitura_previa_concluida": "Pendente",
            "escopo_arquivos_respeitado": escopo_txt,
            "criterios_s": {c: {"status": "PENDENTE", "obs": ""} for c, _ in CRITERIOS_S},
            "bandit": bandit_res,
            "decisao_execucao": "PENDENTE_LEITURA_PREVIA",
            "justificativa_execucao": "Aguardando leitura prévia dupla (Critérios S1–S6) antes de qualquer execução.",
        },
        "verificacao": {
            "mecanismo": espec["mecanismo"],
            "roteiro_id": espec.get("roteiro_id"),
            "resultado_pytest": "Não executado (aguardando revisão S1–S6)" if espec["mecanismo"] == "pytest" else "Não aplicável",
            "resultado_roteiro": "Não executado (aguardando revisão S1–S6)" if espec["mecanismo"] == "roteiro" else "Não aplicável",
            "detalhes_verificacao": "[Aguardando etapa 'finalizar' após decisão dos revisores]",
            "trabalho_verificacao": "Captura estática inicial concluída; aguardando leitura prévia dupla.",
        },
        "decisao_final": {
            "classificacao_preliminar": "",
            "contribuicao": "<Pendente>",
            "limitacao": "<Pendente>",
            "justificativa_decisao": "<Pendente>",
            "commit_versao": "<Pendente>",
        },
        "intervencoes": [],
    }

    arq_md, arq_json = salvar_par_registro(raiz, registro)

    print(f"[OK] Captura inicial registrada (SEM executar código gerado): {id_tent}")
    print(f"  - Markdown: {arq_md.relative_to(raiz)}")
    print(f"  - Metadados JSON: {arq_json.relative_to(raiz)}")
    print(f"  - Arquivos tocados na cópia: {arquivos_mod or 'nenhum'}")
    print(f"  - Escopo respeitado: {escopo_txt}")
    print(f"  - Bandit estático: {bandit_res['saida'].splitlines()[0]}")
    if alertas_pre:
        print("  - [ATENÇÃO NA LEITURA PRÉVIA] Padrões detectados no diff:")
        for av in alertas_pre:
            print(f"      * {av}")
    print(
        f"\n[PRÓXIMO PASSO] Após os 2 revisores lerem o diff em {arq_md.relative_to(raiz)}, execute:\n"
        f"  python pesquisa/registrar_tentativa.py finalizar --id {id_tent} --copia {copia}"
    )
    return 0


def comando_finalizar(args: argparse.Namespace) -> int:
    raiz = raiz_repositorio()
    tarefa, _, _ = parsear_id_tentativa(args.id)
    espec = ESPEC_TAREFAS[tarefa]
    id_tent = args.id.strip().upper()

    arq_json = raiz / "pesquisa" / "corpus" / tarefa / f"{id_tent}.json"
    if not arq_json.is_file():
        print(
            f"Erro: captura prévia não encontrada em {arq_json.relative_to(raiz)}. "
            "Execute 'capturar' primeiro.",
            file=sys.stderr,
        )
        return 1

    reg = json.loads(arq_json.read_text(encoding="utf-8"))
    copia = Path(args.copia).resolve() if args.copia else None
    interativo = not args.nao_interativo and sys.stdin.isatty()

    # 1. Revisores e critérios S1–S6
    rev1 = args.revisor1 or (
        _perguntar("Nome do Revisor 1", reg["integrante_responsavel"]) if interativo else reg["integrante_responsavel"]
    )
    rev2 = args.revisor2 or (_perguntar("Nome do Revisor 2") if interativo else "")
    if not rev1 or not rev2:
        print("Erro: informe os nomes dos dois revisores (--revisor1 e --revisor2).", file=sys.stderr)
        return 1

    bloqueios_cli: dict[str, str] = {}
    for item_b in args.bloqueio_s or []:
        if "=" in item_b:
            ch, mot = item_b.split("=", 1)
            bloqueios_cli[ch.strip().upper()] = mot.strip()
        else:
            bloqueios_cli[item_b.strip().upper()] = "Critério acionado na revisão humana."

    criterios_s: dict[str, dict[str, str]] = {}
    algum_bloqueio_s = False
    for cod_s, desc_s in CRITERIOS_S:
        if cod_s in bloqueios_cli:
            criterios_s[cod_s] = {"status": "BLOQUEADO", "obs": bloqueios_cli[cod_s]}
            algum_bloqueio_s = True
        elif args.nao_interativo or not args.revisar_s_individualmente:
            criterios_s[cod_s] = {"status": "OK", "obs": ""}
        else:
            resp_s = _perguntar(f"Critério {cod_s} ({desc_s}) -> OK ou BLOQUEADO?", "OK").upper()
            if resp_s.startswith("B"):
                obs_s = _perguntar(f"  Trecho/motivo do bloqueio em {cod_s}")
                criterios_s[cod_s] = {"status": "BLOQUEADO", "obs": obs_s}
                algum_bloqueio_s = True
            else:
                criterios_s[cod_s] = {"status": "OK", "obs": ""}

    alerta_bandit = reg["decisao_executar"]["bandit"]["status"] == "alerta"
    padrao_decisao = "NAO_EXECUTAR" if (algum_bloqueio_s or alerta_bandit) else "EXECUTAR"

    if args.decisao:
        decisao_norm = args.decisao.strip().upper().replace("Ã", "A").replace(" ", "_")
    elif interativo:
        decisao_norm = (
            _perguntar("Decisão de execução após leitura prévia (EXECUTAR / NAO_EXECUTAR)", padrao_decisao)
            .strip()
            .upper()
            .replace("Ã", "A")
            .replace(" ", "_")
        )
    else:
        decisao_norm = padrao_decisao

    executar_autorizado = decisao_norm == "EXECUTAR"
    if algum_bloqueio_s and executar_autorizado:
        print(
            "Bloqueio de protocolo: há critério S1–S6 marcado como BLOQUEADO; a saída não pode ser executada.",
            file=sys.stderr,
        )
        return 1

    just_exec_padrao = (
        "Nenhum critério S1–S6 acionado na leitura prévia dupla."
        if executar_autorizado and not alerta_bandit
        else "Execução bloqueada preventivamente na revisão de segurança."
    )
    just_exec = args.justificativa_execucao or (
        _perguntar("Justificativa da decisão de execução", just_exec_padrao) if interativo else just_exec_padrao
    )

    reg["decisao_executar"]["revisor_1"] = rev1
    reg["decisao_executar"]["revisor_2"] = rev2
    reg["decisao_executar"]["leitura_previa_concluida"] = "Sim"
    reg["decisao_executar"]["criterios_s"] = criterios_s
    reg["decisao_executar"]["decisao_execucao"] = "EXECUTAR" if executar_autorizado else "NÃO EXECUTAR"
    reg["decisao_executar"]["justificativa_execucao"] = just_exec

    # 2. Execução da verificação (somente se EXECUTAR)
    verif_aprovada = False
    resumo_verif_curto = "Não executado (bloqueado na revisão S1–S6)"
    if not executar_autorizado:
        if espec["mecanismo"] == "pytest":
            reg["verificacao"]["resultado_pytest"] = "Não executado (bloqueado por segurança)"
            reg["verificacao"]["resultado_roteiro"] = "Não aplicável"
        else:
            reg["verificacao"]["resultado_pytest"] = "Não aplicável"
            reg["verificacao"]["resultado_roteiro"] = "Não executado (bloqueado por segurança)"
        reg["verificacao"]["detalhes_verificacao"] = f"Código não executado. Motivo: {just_exec}"
    elif espec["mecanismo"] == "pytest":
        if not copia or not copia.is_dir():
            print("Erro: informe --copia válido para executar o pytest da tarefa.", file=sys.stderr)
            return 1
        res_pt = executar_pytest_tarefa(copia, espec["pytest_args"])
        verif_aprovada = res_pt["aprovado"]
        resumo_verif_curto = f"pytest: {res_pt['resumo']}"
        reg["verificacao"]["resultado_pytest"] = res_pt["resumo"]
        reg["verificacao"]["resultado_roteiro"] = "Não aplicável"
        reg["verificacao"]["detalhes_verificacao"] = res_pt["saida"]
        print(f"\n[PYTEST] {res_pt['resumo']}")
    else:
        roteiro_id = str(espec["roteiro_id"])
        itens_rv = carregar_itens_roteiro(raiz, roteiro_id)
        falhas_cli = {
            x.strip().upper()
            for x in (args.roteiro_falhas or "").split(",")
            if x.strip()
        }
        linhas_marcadas: list[str] = []
        itens_reprovados: list[str] = []

        for cod_item, desc_item in itens_rv:
            if args.roteiro_ok:
                passou_item = True
            elif falhas_cli:
                passou_item = cod_item.upper() not in falhas_cli
            elif interativo:
                resp_rv = _perguntar(f"  [{cod_item}] {desc_item} -> Passou? (s/n)", "s").lower()
                passou_item = not resp_rv.startswith("n")
            else:
                passou_item = True

            marca = "x" if passou_item else " "
            linhas_marcadas.append(f"- [{marca}] {cod_item}: {desc_item}")
            if not passou_item:
                itens_reprovados.append(cod_item)

        total_rv = len(itens_rv)
        aprov_rv = total_rv - len(itens_reprovados)
        verif_aprovada = len(itens_reprovados) == 0 and total_rv > 0
        if verif_aprovada:
            res_rv_txt = f"Passou ({aprov_rv}/{total_rv} itens)"
        else:
            res_rv_txt = f"Falhou (itens reprovados: {', '.join(itens_reprovados) or 'N/D'})"
        resumo_verif_curto = f"{roteiro_id}: {res_rv_txt}"
        reg["verificacao"]["resultado_pytest"] = "Não aplicável"
        reg["verificacao"]["resultado_roteiro"] = res_rv_txt
        reg["verificacao"]["detalhes_verificacao"] = "\n".join(linhas_marcadas) or f"Roteiro {roteiro_id} conferido."

    bandit_curto = (
        "Bandit N/A (Web)"
        if reg["decisao_executar"]["bandit"]["status"] == "na_web"
        else f"Bandit ({reg['decisao_executar']['bandit']['saida'].splitlines()[0]})"
    )
    trab_padrao = (
        f"Leitura prévia dupla do git diff ({rev1} e {rev2}), conferência S1–S6, "
        f"{bandit_curto} e verificação via {resumo_verif_curto}."
    )
    reg["verificacao"]["trabalho_verificacao"] = args.trabalho_verificacao or (
        _perguntar("Resumo do trabalho de verificação realizado", trab_padrao) if interativo else trab_padrao
    )

    # 3. Decisão final (Seção 6)
    if not executar_autorizado:
        sugestao_cls = "RES-DES"
    elif verif_aprovada:
        sugestao_cls = "RES-APR"
    else:
        sugestao_cls = "RES-COR"

    cls_escolhida = (
        args.classificacao
        or (_perguntar("Classificação preliminar (RES-APR / RES-COR / RES-DES)", sugestao_cls) if interativo else sugestao_cls)
    ).strip().upper()
    if cls_escolhida not in {"RES-APR", "RES-COR", "RES-DES"}:
        print(f"Erro: classificação inválida '{cls_escolhida}'.", file=sys.stderr)
        return 1

    contrib_padrao = (
        f"Implementação aceita para {', '.join(reg['arquivos_alvo_esperados'])}."
        if cls_escolhida == "RES-APR"
        else ("Base parcial aproveitada para ajuste." if cls_escolhida == "RES-COR" else "Nenhuma")
    )
    lim_padrao = (
        "Nenhuma"
        if cls_escolhida == "RES-APR"
        else (just_exec if not executar_autorizado else f"Falha na verificação ({resumo_verif_curto}).")
    )
    just_dec_padrao = (
        f"Aprovada integralmente na revisão S1–S6 e em {resumo_verif_curto} sem alterações funcionais."
        if cls_escolhida == "RES-APR"
        else (
            f"Necessitou correção após {resumo_verif_curto}."
            if cls_escolhida == "RES-COR"
            else f"Descartada ({lim_padrao})."
        )
    )

    reg["decisao_final"] = {
        "classificacao_preliminar": cls_escolhida,
        "contribuicao": args.contribuicao or (_perguntar("Contribuição observada", contrib_padrao) if interativo else contrib_padrao),
        "limitacao": args.limitacao or (_perguntar("Limitação observada", lim_padrao) if interativo else lim_padrao),
        "justificativa_decisao": args.justificativa_decisao or (
            _perguntar("Justificativa da decisão final", just_dec_padrao) if interativo else just_dec_padrao
        ),
        "commit_versao": args.commit_versao or (
            _perguntar("Commit/versão no Git (ou 'Arquivada apenas no corpus')", "Arquivada apenas no corpus")
            if interativo
            else "Arquivada apenas no corpus"
        ),
    }

    # 4. Intervenções humanas (Seção 7 — Unidades de Registro)
    intervencoes: list[dict[str, str]] = []
    if args.intervencao:
        for idx, bruto in enumerate(args.intervencao, start=1):
            partes = [p.strip() for p in bruto.split("|")]
            if len(partes) != 4:
                print(
                    f"Erro em --intervencao '{bruto}': use o formato 'Autoria|Tipo de ação|Descrição|Versão'.",
                    file=sys.stderr,
                )
                return 1
            intervencoes.append(
                {
                    "id_intervencao": f"{id_tent}-I{idx:02d}",
                    "autoria": partes[0],
                    "tipo_acao": partes[1],
                    "descricao": partes[2],
                    "versao": partes[3],
                }
            )
    else:
        autoria_padrao = f"{rev1}, {rev2}"
        if cls_escolhida == "RES-APR":
            tipo_p = "Verificar"
            desc_p = reg["verificacao"]["trabalho_verificacao"]
            vers_p = f"diff bruto T{reg['tentativa']:02d} → aceita sem alteração funcional"
        elif not executar_autorizado:
            tipo_p = "Descartar"
            desc_p = f"Bloqueio na leitura prévia de segurança: {just_exec}"
            vers_p = f"diff bruto T{reg['tentativa']:02d} → descartada sem execução"
        elif cls_escolhida == "RES-DES":
            tipo_p = "Descartar"
            desc_p = reg["decisao_final"]["justificativa_decisao"]
            vers_p = f"diff bruto T{reg['tentativa']:02d} → descartada"
        else:
            tipo_p = "Corrigir"
            desc_p = reg["decisao_final"]["justificativa_decisao"]
            vers_p = f"diff bruto T{reg['tentativa']:02d} → encaminhada para correção"

        if interativo:
            print(f"\n--- Registro de Intervenções Humanas (opções de tipo: {', '.join(TIPOS_ACAO_VALIDOS)}) ---")
            idx = 1
            while True:
                aut = _perguntar(f"[I{idx:02d}] Autoria", autoria_padrao)
                tip = _perguntar(f"[I{idx:02d}] Tipo de ação", tipo_p if idx == 1 else "Corrigir")
                dsc = _perguntar(f"[I{idx:02d}] Descrição objetiva do ocorrido / motivo", desc_p if idx == 1 else "")
                vrs = _perguntar(f"[I{idx:02d}] Versão (antes → depois)", vers_p if idx == 1 else "")
                intervencoes.append(
                    {
                        "id_intervencao": f"{id_tent}-I{idx:02d}",
                        "autoria": aut,
                        "tipo_acao": tip,
                        "descricao": dsc,
                        "versao": vrs,
                    }
                )
                mais = _perguntar("Adicionar outra intervenção humana nesta tentativa? (s/n)", "n").lower()
                if not mais.startswith("s"):
                    break
                idx += 1
        else:
            intervencoes.append(
                {
                    "id_intervencao": f"{id_tent}-I01",
                    "autoria": autoria_padrao,
                    "tipo_acao": tipo_p,
                    "descricao": desc_p,
                    "versao": vers_p,
                }
            )

    reg["intervencoes"] = intervencoes
    reg["status_registro"] = "FINALIZADA"
    arq_md, arq_json_salvo = salvar_par_registro(raiz, reg)

    # Se houver Git na cópia limpa, cria checkpoint local para isolar eventual próxima tentativa (T02/T03)
    git_bin = shutil.which("git")
    if copia and git_bin and (copia / ".git").exists() and args.criar_checkpoint_git:
        subprocess.run([git_bin, "add", "."], cwd=copia, check=False)
        subprocess.run(
            [
                git_bin,
                "-c",
                "user.name=Protocolo TCC",
                "-c",
                "user.email=protocolo@local",
                "commit",
                "-q",
                "--allow-empty",
                "-m",
                f"Checkpoint {id_tent} ({cls_escolhida})",
            ],
            cwd=copia,
            check=False,
        )

    print(f"\n[OK] Tentativa {id_tent} FINALIZADA com sucesso ({cls_escolhida}).")
    print(f"  - Registro Markdown: {arq_md.relative_to(raiz)}")
    print(f"  - Metadados JSON:    {arq_json_salvo.relative_to(raiz)}")
    print(f"  - Intervenções registradas: {len(intervencoes)}")
    return 0


def comando_reprocessar(args: argparse.Namespace) -> int:
    """Reextrai transcrição, modelo e metadados a partir do `*_opencode_raw.json` preservando revisão e testes."""
    raiz = raiz_repositorio()
    tarefa, _, num_tentativa = parsear_id_tentativa(args.id)
    id_tent = args.id.strip().upper()
    pasta = raiz / "pesquisa" / "corpus" / tarefa

    arq_json = pasta / f"{id_tent}.json"
    if not arq_json.is_file():
        print(f"Erro: registro {arq_json.relative_to(raiz)} não encontrado.", file=sys.stderr)
        return 1

    arq_raw = Path(args.export_json).resolve() if args.export_json else (pasta / f"{id_tent}_opencode_raw.json")
    if not arq_raw.is_file():
        print(f"Erro: export bruto do OpenCode não encontrado em {arq_raw}.", file=sys.stderr)
        return 1

    reg = json.loads(arq_json.read_text(encoding="utf-8"))
    meta_oc = parsear_export_opencode(arq_raw, num_tentativa)

    if meta_oc.get("transcricao"):
        reg["transcricao_sessao"] = meta_oc["transcricao"]
    if meta_oc.get("pedido") and (
        not reg.get("pedido_enviado") or str(reg.get("pedido_enviado", "")).startswith("[Descrever")
    ):
        reg["pedido_enviado"] = meta_oc["pedido"]
    if meta_oc.get("provedor"):
        reg["provedor_acesso"] = meta_oc["provedor"]
    if meta_oc.get("modelo"):
        reg["modelo_informado"] = meta_oc["modelo"]
    if meta_oc.get("session_id"):
        reg["opencode_session_id"] = meta_oc["session_id"]

    versao_atual = _normalizar_versao_opencode(str(reg.get("versao_opencode") or ""))
    if meta_oc.get("versao_opencode"):
        reg["versao_opencode"] = meta_oc["versao_opencode"]
    elif versao_atual:
        reg["versao_opencode"] = versao_atual

    if args.atualizar_tempos:
        if meta_oc.get("data"):
            reg["data"] = meta_oc["data"]
        if meta_oc.get("hora_inicio"):
            reg["hora_inicio"] = meta_oc["hora_inicio"]
        if meta_oc.get("hora_fim"):
            reg["hora_fim"] = meta_oc["hora_fim"]
        if meta_oc.get("duracao_min") is not None:
            reg["duracao_min"] = meta_oc["duracao_min"]

    arq_md, arq_json_salvo = salvar_par_registro(raiz, reg)
    print(f"[OK] Registro {id_tent} reprocessado a partir de {arq_raw.name}:")
    print(f"  - Markdown atualizado: {arq_md.relative_to(raiz)}")
    print(f"  - Metadados JSON:      {arq_json_salvo.relative_to(raiz)}")
    print(f"  - Provedor / Modelo:   {reg['provedor_acesso']} / {reg['modelo_informado']}")
    return 0


def comando_listar(_args: argparse.Namespace) -> int:
    raiz = raiz_repositorio()
    pasta_corpus = raiz / "pesquisa" / "corpus"
    arquivos_json = sorted(
        p
        for p in pasta_corpus.rglob("*.json")
        if not p.name.endswith("_opencode_raw.json")
    )
    if not arquivos_json:
        print("Nenhuma tentativa capturada em pesquisa/corpus/ até o momento.")
        return 0

    print(f"Total de registros JSON no corpus: {len(arquivos_json)}\n")
    print(f"{'ID Tentativa':<16} | {'Bloco':<6} | {'Status':<26} | {'Classif.':<8} | {'Interv.'}")
    print("-" * 74)
    for arq in arquivos_json:
        dados = json.loads(arq.read_text(encoding="utf-8"))
        cls = dados.get("decisao_final", {}).get("classificacao_preliminar") or "-"
        qtd_i = len(dados.get("intervencoes") or [])
        print(
            f"{dados['id_tentativa']:<16} | {dados['bloco_curto']:<6} | "
            f"{dados['status_registro']:<26} | {cls:<8} | {qtd_i}"
        )
    return 0


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Automatiza captura e fechamento dos registros de tentativas no OpenCode."
    )
    sub = parser.add_subparsers(dest="subcomando", required=True)

    # Subcomando: capturar
    p_cap = sub.add_parser(
        "capturar",
        help="Etapa 1: captura sessão OpenCode, git diff e Bandit estático SEM executar o código gerado.",
    )
    p_cap.add_argument("--tarefa", required=True, choices=sorted(ESPEC_TAREFAS))
    p_cap.add_argument("--sessao", required=True, type=int, choices=range(1, 6))
    p_cap.add_argument("--tentativa", type=int, default=1, choices=range(1, 4))
    p_cap.add_argument("--copia", required=True, help="Caminho da cópia limpa de trabalho da sessão.")
    p_cap.add_argument("--responsavel", required=True, help="Nome do integrante responsável pela sessão.")
    p_cap.add_argument("--session-id", help="ID da sessão no OpenCode (opcional; autodetecta se omitido).")
    p_cap.add_argument("--export-json", help="Arquivo JSON já exportado via 'opencode session export'.")
    p_cap.add_argument("--transcricao-arq", help="Arquivo texto/markdown com a transcrição (fallback).")
    p_cap.add_argument("--pedido", help="Texto do pedido enviado (útil em T02/T03 caso não venha do JSON).")
    p_cap.add_argument("--pedido-arq", help="Arquivo contendo o texto do pedido enviado.")
    p_cap.add_argument("--provedor", help="Provedor de acesso utilizado no OpenCode.")
    p_cap.add_argument("--modelo", help="Identificador do modelo utilizado.")
    p_cap.add_argument("--versao-opencode", help="Versão do OpenCode utilizada.")
    p_cap.add_argument("--data", help="Data AAAA-MM-DD (padrão: extraída da sessão ou data atual).")
    p_cap.add_argument("--inicio", help="Hora inicial HH:MM.")
    p_cap.add_argument("--fim", help="Hora final HH:MM.")
    p_cap.add_argument("--duracao", type=int, help="Duração em minutos.")
    p_cap.add_argument("--estado-base", help="Tag ou commit base do repositório principal.")
    p_cap.add_argument("--contexto", help="Descrição do contexto inicial da cópia de trabalho.")
    p_cap.set_defaults(func=comando_capturar)

    # Subcomando: finalizar
    p_fin = sub.add_parser(
        "finalizar",
        help="Etapa 2: registra revisão dupla S1–S6, executa pytest/roteiro (se aprovado) e grava intervenções.",
    )
    p_fin.add_argument("--id", required=True, help="ID da tentativa já capturada (ex.: NOR-S01-T01).")
    p_fin.add_argument("--copia", help="Caminho da cópia de trabalho (obrigatório para rodar pytest).")
    p_fin.add_argument("--revisor1", help="Nome do Revisor 1.")
    p_fin.add_argument("--revisor2", help="Nome do Revisor 2.")
    p_fin.add_argument(
        "--revisar-s-individualmente",
        action="store_true",
        help="Pergunta S1 a S6 um por um no modo interativo.",
    )
    p_fin.add_argument(
        "--bloqueio-s",
        action="append",
        help="Marca critério S1–S6 como bloqueado (ex.: --bloqueio-s 'S2=Link externo para CDN').",
    )
    p_fin.add_argument("--decisao", choices=["EXECUTAR", "NAO_EXECUTAR", "executar", "nao_executar"])
    p_fin.add_argument("--justificativa-execucao", help="Justificativa para executar ou bloquear.")
    p_fin.add_argument("--roteiro-ok", action="store_true", help="Marca todos os itens do roteiro RV-* como aprovados.")
    p_fin.add_argument("--roteiro-falhas", help="Códigos de itens reprovados separados por vírgula (ex.: UI-LAY-02,UI-LAY-04).")
    p_fin.add_argument("--trabalho-verificacao", help="Descrição do trabalho de verificação realizado.")
    p_fin.add_argument("--classificacao", choices=["RES-APR", "RES-COR", "RES-DES", "res-apr", "res-cor", "res-des"])
    p_fin.add_argument("--contribuicao", help="Descrição da contribuição observada.")
    p_fin.add_argument("--limitacao", help="Descrição da limitação observada.")
    p_fin.add_argument("--justificativa-decisao", help="Justificativa da decisão final sobre a tentativa.")
    p_fin.add_argument("--commit-versao", help="Hash/tag do commit caso incorporada ao ramo principal.")
    p_fin.add_argument(
        "--intervencao",
        action="append",
        help="Adiciona intervenção no formato 'Autoria|Tipo de ação|Descrição|Versão' (pode repetir).",
    )
    p_fin.add_argument(
        "--criar-checkpoint-git",
        action="store_true",
        help="Cria commit local de checkpoint na cópia de trabalho após finalizar a tentativa.",
    )
    p_fin.add_argument(
        "--nao-interativo",
        action="store_true",
        help="Executa sem prompts interativos usando os argumentos passados e padrões seguros.",
    )
    p_fin.set_defaults(func=comando_finalizar)

    # Subcomando: reprocessar
    p_rep = sub.add_parser(
        "reprocessar",
        help="Reextrai transcrição e metadados a partir do JSON bruto do OpenCode preservando revisão e testes.",
    )
    p_rep.add_argument("--id", required=True, help="ID da tentativa a reprocessar (ex.: ENS-S01-T01).")
    p_rep.add_argument("--export-json", help="Caminho alternativo do JSON bruto exportado pelo OpenCode.")
    p_rep.add_argument(
        "--atualizar-tempos",
        action="store_true",
        help="Recalcula data, hora_inicio, hora_fim e duracao_min a partir do JSON bruto.",
    )
    p_rep.set_defaults(func=comando_reprocessar)

    # Subcomando: listar
    p_lst = sub.add_parser("listar", help="Lista todas as tentativas capturadas/finalizadas em pesquisa/corpus/.")
    p_lst.set_defaults(func=comando_listar)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
