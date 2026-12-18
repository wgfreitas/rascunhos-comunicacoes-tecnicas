# Protótipo para Padronização de Comunicações Técnicas (TCC — AKCIT / UFG)

Repositório oficial e base congelada do Trabalho de Conclusão de Curso **"Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas"**.

- **Autores:** Daniel Moreira Cardoso, Maria Eduarda Silva Borba e Wagner Luís Cardozo Gomes de Freitas
- **Programa:** Especialização em Engenharia de Software (Automação e Inovação com Inteligência Artificial Generativa) — AKCIT / UFG (2026)
- **Documento norteador:** *Stage 2 — Planejamento — Projeto de Pesquisa (versão atualizada de 16/12/2026)*

---

## 1. Visão Geral da Arquitetura e Estado Atual da Base Congelada

O produto objeto da investigação é uma **aplicação web local, de tela única**, formada por:
1. **Backend (`backend/`):** API HTTP local em **Python 3.11.9** e **FastAPI**, servida por **Uvicorn** e estruturada com **Pydantic**, responsável pelas funções de validação, composição e exportação, além de servir os arquivos estáticos da interface na mesma origem (`http://127.0.0.1:8000`).
2. **Frontend (`frontend/`):** página web em **HTML5, CSS3 e JavaScript puro (ES Modules)**, sem bibliotecas externas nem recursos de CDN, estruturada em **duas colunas**:
   - *Coluna esquerda:* formulário com 6 campos (modelo, destinatário, ativo ou referência, situação, ação ou solicitação e prazo opcional em `dd/mm/aaaa`) e botão de geração;
   - *Coluna direita:* pré-visualização do assunto e do corpo com botão de cópia, seletor único de formato (**TXT**, **Markdown**, **HTML** ou **PDF**) e botão de download sem recarregar a página.

### Bloco 0 (Infraestrutura) Já Implementado Manualmente na Preparação
Conforme previsto nas Seções 6.3 e 6.4 do Projeto de Pesquisa, este repositório **já traz implementada manualmente a infraestrutura do Bloco 0** seguindo os contratos congelados (documentada em `docs/bloco0_referencia_manual.md` e verificada por `tests/test_health.py`):
- **`INF-APP` (`backend/app.py`):** aplicação FastAPI configurada com `GET /health`, registro de `backend.rotas.router` (`/api`), tratadores padronizados em português para `RequestValidationError` (`422`) e `Exception` (`500`), e servimento estático de `frontend/` em `"/"` na mesma origem local;
- **`INF-SCH` (`backend/schemas.py`):** 8 modelos Pydantic v2 de entrada, saída e erro (`ModeloItem`, `ListaModelosResponse`, `RascunhoRequest`, `RascunhoGeradoResponse`, `ExportacaoRequest`, `ExportacaoResultado`, `ErroValidacaoResponse`, `ErroInternoResponse`);
- **`INF-UI` (`frontend/index.html`, `frontend/styles.css`, `frontend/api.js`):** casca HTML5 válida em português, folha de estilos com todas as variáveis CSS `:root` e estilos-base do protótipo visual, e cliente HTTP `fetch` completo (`listarModelos`, `gerarRascunho`, `exportarRascunho`).

### Restrições Arquiteturais e Metodológicas
- **Operação estritamente local (Requisito A5):** não utiliza IA em tempo de uso, não envia mensagens, não utiliza banco de dados e não grava histórico no servidor (o único histórico admitido é o da tarefa opcional `INT-SES`, restrito ao `localStorage` do navegador).
- **Dependências controladas (Critério S4):** as 13 funções centrais do núcleo (`NOR`, `VAL`, `PRZ`, `MSG`, `CAR`, `MAR`, `GER`, `PON`, `EXP`, `MKD`, `HTM`, `PDF`, `NOM`) utilizam exclusivamente a biblioteca-padrão do Python, com única exceção de `PDF` (`fpdf2` com fontes locais `DejaVuSans`). A camada HTTP usa `fastapi`, `uvicorn` e `pydantic`. A lista auditada completa está em `spec/pacotes_aprovados.md`.
- **Ferramenta de GenAI (Rodada-Base):** agente de código aberto **OpenCode**, configurado com o modelo **DeepSeek-V4.1-Flash** (`deepseek-v4-1-flash`) por meio do arquivo versionado `opencode.json`, que permite apenas leitura e edição na cópia de trabalho e **nega execução de comandos (`bash: deny`), acesso à rede (`webfetch: deny`) e diretórios externos (`external_directory: deny`)**.

---

## 2. Estrutura de Diretórios do Repositório

```text
rascunhos-comunicacoes-tecnicas/
├── .gitattributes                         # Padronização de quebras de linha LF e arquivos binários
├── .gitignore                             # Exclusão de .venv/, caches, .opencode/, *.tar.gz e temporários
├── README.md                              # Plano de execução do Stage 3/4 e guia de reprodução (A6)
├── opencode.json                          # Configuração congelada do OpenCode (sem bash, web, MCP ou plugins)
├── pyproject.toml                         # Configuração do pytest
├── requirements-base.txt                  # Pacotes diretos aprovados pelo grupo
├── requirements.txt                       # Dependências com versões fixadas para reprodução (A6)
├── assets/
│   └── fonts/                             # Fontes TrueType UTF-8 locais (DejaVuSans) para geração de PDF
├── templates/                             # Três textos-base fixos em UTF-8 (LF), redigidos sem GenAI
├── backend/                               # Camada de servidor local e núcleo em Python
│   ├── __init__.py
│   ├── app.py                             # [PRONTO — INF-APP] App FastAPI, /health, erros 422/500 e estáticos
│   ├── schemas.py                         # [PRONTO — INF-SCH] 8 modelos Pydantic v2 do contrato congelado
│   ├── validacao.py                       # [STUB Stage 3] Funções NOR, VAL, PRZ e MSG (Bloco 1)
│   ├── composicao.py                      # [STUB Stage 3] Funções CAR, MAR, GER e PON (Bloco 1)
│   ├── exportacao.py                      # [STUB Stage 3] Funções EXP, MKD, HTM, PDF e NOM (Bloco 1)
│   └── rotas.py                           # [STUB Stage 3] Rotas /api/modelos, /gerar e /exportar (API-END)
├── frontend/                              # Camada de interface web local (HTML + CSS + JS puro)
│   ├── index.html                         # [PRONTO — INF-UI] Casca HTML5 local -> evoluída em UI-LAY (Bloco 2)
│   ├── styles.css                         # [PRONTO — INF-UI] Tokens CSS e base -> evoluída em UI-LAY (Bloco 2)
│   ├── api.js                             # [PRONTO — INF-UI] Cliente fetch local para as 3 rotas da API
│   ├── ui.js                              # [STUB Stage 3] Comportamento DOM (UI-FRM, UI-PRV, UI-EXP)
│   └── integracao.js                      # [STUB Stage 3] Integração página-API (INT-GER, INT-DWN, INT-SES)
├── tests/                                 # Suíte automatizada em pytest (separada da interface)
│   ├── test_health.py                     # Prova mínima Stage 2 + verificação completa do Bloco 0
│   ├── test_validacao.py                  # Testes parametrizados congelados (NOR, VAL, PRZ, MSG)
│   ├── test_composicao.py                 # Testes parametrizados congelados (CAR, MAR, GER, PON)
│   ├── test_exportacao.py                 # Testes parametrizados congelados (EXP, MKD, HTM, PDF, NOM)
│   └── test_api.py                        # Arquivo reservado para a tarefa TST-API (Bloco 4)
├── spec/                                  # Base congelada de especificações antes do Stage 3
│   ├── requisitos_A1_A6.md                # Requisitos de aceitação A1–A6
│   ├── criterios_seguranca_S1_S6.md       # Critérios S1–S6 para decisão de executar código gerado
│   ├── pacotes_aprovados.md               # Lista oficial de pacotes aprovados (Critério S4)
│   ├── contratos_api.md                   # Contratos HTTP/JSON congelados das 4 rotas e códigos 200/422
│   ├── prototipo_visual_tela.md           # Especificação visual, tokens CSS e mapa de IDs do DOM
│   ├── prototipo_visual_tela.svg          # Wireframe vetorial de referência da tela em duas colunas
│   ├── exemplos_e_casos_fronteira.md      # 6 cenários canônicos completos e casos de fronteira congelados
│   ├── roteiros_verificacao.md            # Roteiros itemizados para Bloco 0, API-END, Bloco 2 e Bloco 3
│   ├── protocolo_opencode.md              # Guia operacional de sessões isoladas, automação e contingência
│   └── contratos_e_prompts/               # 26 contratos e prompts congelados (um arquivo .md por tarefa)
├── pesquisa/                              # Instrumentos metodológicos, automação do corpus e análise (Stages 2–5)
│   ├── __init__.py
│   ├── livro_de_codigos.md                # Livro de códigos (Bardin, 2016; Oliveira, 2008; Sampaio & Lycarião, 2021)
│   ├── template_registro_tentativa.md     # Modelo padronizado de registro (<TAREFA>-S00-T00.md)
│   ├── decisao_escopo_pos_piloto.md       # Registro formal da decisão sobre Bloco 0, opcionais e nº de sessões
│   ├── matriz_rastreabilidade.md          # Matriz requisito – teste/roteiro – resultado – versão
│   ├── preparar_sessao.py                 # Gera cópia limpa e audita isolamento da sessão do OpenCode
│   ├── registrar_tentativa.py             # Automação em 2 etapas (capturar -> leitura S1–S6 -> finalizar / listar)
│   ├── piloto/                            # Tarefa de ensaio (ENS) fora da rodada-base para calibração no Stage 2
│   ├── codificacao/
│   │   ├── base_unidades.csv              # Planilha-base de unidades de registro
│   │   ├── gerar_planilhas_codificacao.py # Varre pesquisa/corpus/ e gera CSVs para os Codificadores 1 e 2
│   │   ├── calcular_concordancia.py       # Calcula Alfa de Krippendorff e exporta divergências para arbitragem
│   │   └── consolidar_resultados.py       # Reconcilia arbitragem e gera dataset final + tabelas Markdown do TCC
│   └── corpus/                            # Diretórios de arquivamento para ENS, 26 tarefas e contingencia/
└── docs/
    ├── bloco0_referencia_manual.md            # Registro de verificação da implementação manual do Bloco 0
    └── guia_passo_a_passo_piloto_e_stage3.md  # Guia operacional passo a passo do Piloto (ENS) e Stage 3
```

---

## 3. Plano de Trabalho e Automação Metodológica (Stages 2, 3 e 4)

### Fase A — Fechamento da Base Congelada (Fim do Stage 2)

1. **Verificação do ambiente e do Bloco 0 nas 3 máquinas:** instalar `requirements.txt` em `.venv` com Python `3.11.9`, executar `pytest tests/test_health.py` e subir o servidor local (`uvicorn backend.app:app --host 127.0.0.1 --port 8000`).
2. **Piloto de codificação (`ENS`):** preparar cópia limpa (`--tarefa ENS`), executar no OpenCode (`deepseek-v4-1-flash`), registrar com `pesquisa/registrar_tentativa.py` e calibrar o Livro de Códigos usando `pesquisa/codificacao/gerar_planilhas_codificacao.py --escopo piloto --saida-dir pesquisa/piloto/codificacao`.
3. **Decisão pós-piloto e congelamento:** preencher `pesquisa/decisao_escopo_pos_piloto.md`, atualizar o Livro de Códigos para `v1.0 — Congelada` e criar a tag `git tag -a v0.0-stage2-congelado`.

### Fase B — Ordem de Execução no Stage 3 (Semanas 6 a 8)

Com o **Bloco 0 concluído na preparação**, a rodada-base inicia diretamente com **Bloco 1 e Bloco 2 em paralelo**:

| Ordem | Bloco | Tarefas | Alvo no repositório | Verificação principal |
| :--- | :--- | :--- | :--- | :--- |
| **Preparação (Stage 2)** | **Bloco 0 — Infraestrutura (Concluído manualmente)** | `INF-APP`, `INF-SCH`, `INF-UI` | `backend/app.py`, `backend/schemas.py`, `frontend/index.html`, `frontend/styles.css`, `frontend/api.js` | `pytest tests/test_health.py` + `docs/bloco0_referencia_manual.md` |
| **1º (Paralelo A)** | **Bloco 1 — Backend (Núcleo + API)** | Validação: `NOR`, `VAL`, `PRZ`, `MSG`<br>Composição: `CAR`, `MAR`, `GER`, `PON`<br>Exportação: `EXP`, `MKD`, `HTM`, `PDF`, `NOM`<br>Rotas: `API-END` | Exclusivamente `backend/` (`validacao.py`, `composicao.py`, `exportacao.py`, `rotas.py`) | `pytest tests/test_validacao.py tests/test_composicao.py tests/test_exportacao.py` + Roteiro `RV-API-END` |
| **1º (Paralelo B)** | **Bloco 2 — Interface Web** | `UI-LAY`, `UI-FRM`, `UI-PRV`, `UI-EXP` | Exclusivamente `frontend/` (`index.html`, `styles.css`, `ui.js`) | Roteiros `RV-UI-*` no navegador |
| **2º** | **Bloco 3 — Integração Página–API** | `INT-GER`, `INT-DWN` *(+ `INT-SES` se adotada)* | `frontend/integracao.js` com Bloco 1 e Bloco 2 já reunidos em `main` | Roteiros `RV-INT-*` com API local ativa |
| **3º** | **Bloco 4 — Testes Automatizados** | `TST-API` *(+ `TST-E2E` se adotada)* | `tests/test_api.py` *(e `tests/test_e2e.py`)* | `pytest` + conferência contra `spec/exemplos_e_casos_fronteira.md` |

### Fase C — Fluxo Automatizado de Cada Sessão no Stage 3 (`preparar_sessao.py` + `registrar_tentativa.py`)

```bash
# 1. Criar cópia limpa e isolada para a sessão (sem pesquisa/corpus/, sem AGENTS.md)
python pesquisa/preparar_sessao.py --tarefa NOR --sessao 1 --destino ../sessoes_trabalho

# 2. (Executar o prompt congelado no OpenCode dentro de ../sessoes_trabalho/NOR-S01)

# 3. Capturar imediatamente metadados da sessão OpenCode, git diff e Bandit estático (SEM executar código gerado)
python pesquisa/registrar_tentativa.py capturar \
    --tarefa NOR --sessao 1 --tentativa 1 \
    --copia ../sessoes_trabalho/NOR-S01 \
    --responsavel "Wagner"

# 4. (Revisores 1 e 2 leem o diff salvo em pesquisa/corpus/NOR/NOR-S01-T01.md conferindo S1–S6)

# 5. Registrar decisão S1–S6, rodar pytest/roteiro RV-* automaticamente (se aprovado) e fechar intervenções
python pesquisa/registrar_tentativa.py finalizar \
    --id NOR-S01-T01 \
    --copia ../sessoes_trabalho/NOR-S01 \
    --criar-checkpoint-git

# Consulta de progresso a qualquer momento:
python pesquisa/registrar_tentativa.py listar
```

### Fase D — Pipeline Automatizado de Análise de Conteúdo no Stage 4 (`pesquisa/codificacao/`)

```bash
# 1. Gerar automaticamente base_unidades.csv, codificador_1.csv e codificador_2.csv (preserva linhas já codificadas)
python pesquisa/codificacao/gerar_planilhas_codificacao.py

# 2. (Codificadores 1 e 2 preenchem de forma cega e independente suas planilhas CSV)

# 3. Validar códigos, calcular Alfa de Krippendorff e exportar divergencias_para_arbitragem.csv
python pesquisa/codificacao/calcular_concordancia.py

# 4. (Terceiro integrante preenche codigo_final_arbitrado, arbitro e justificativa_arbitragem nas divergências)

# 5. Gerar dataset_consolidado.csv e todas as tabelas Markdown prontas para os Stages 4 e 5
python pesquisa/codificacao/consolidar_resultados.py
```

---

## 4. Instalação e Comandos de Verificação

### Preparo do ambiente virtual (`.venv` com Python `3.11.9`)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Linux / macOS / WSL (Bash):**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Comandos principais (a partir da raiz do repositório)

```bash
# 1. Prova mínima do Stage 2 + verificação automatizada do Bloco 0 (7/7 aprovados)
pytest tests/test_health.py

# 2. Suíte completa de referência (Bloco 1 falha apenas com NotImplementedError antes do Stage 3)
pytest

# 3. Análise estática de segurança (Critérios S1–S6 / Bandit)
bandit -r backend/ tests/ -ll

# 4. Iniciar servidor local (API + casca da página na mesma origem)
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Endereços locais:
- **Saúde da API:** [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- **Página web local:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

---

## 5. Checklist de Reprodução por Outro Integrante (Requisito A6)

- [ ] Clonou o repositório e instalou `requirements.txt` em um `.venv` limpo (Python `3.11.9`) sem erros
- [ ] Executou `pytest tests/test_health.py` validando `/health`, esquemas Pydantic e arquivos estáticos do Bloco 0
- [ ] Executou `bandit -r backend/ tests/ -ll` sem apontamentos Média/Alta não justificados
- [ ] Iniciou `uvicorn backend.app:app --host 127.0.0.1 --port 8000` e abriu `http://127.0.0.1:8000/health` e `http://127.0.0.1:8000/` no navegador
- [ ] No Stage 4 (versão `0.1`): executou `pytest` com toda a suíte aprovada, operou o fluxo completo no navegador e abriu os quatro arquivos exportados (TXT, Markdown, HTML e PDF) em editor de texto, navegador e leitor de PDF sem perda de acentos ou símbolos
