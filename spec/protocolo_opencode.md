# Protocolo Operacional de Sessões com OpenCode e Plano de Contingência

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Ferramenta e Modelo:** `OpenCode` + `DeepSeek-V4.1-Flash` (`deepseek-v4-1-flash`)
- **Origem:** Seção 6.4 e Seção 6.5 do Projeto de Pesquisa atualizado (2026-12-16)

---

## 1. Regras de Isolamento de Cada Sessão

1. **Cópia limpa de trabalho:** cada sessão (`S01` a `S05`, ou `S01` a `S03` conforme decisão pós-piloto) deve ser aberta em um diretório novo e limpo fora do repositório principal, gerado a partir do mesmo commit-base da tarefa (`python pesquisa/preparar_sessao.py ...`).
2. **Proibição de instruções ocultas e extensões:**
   - Nenhum arquivo `AGENTS.md` ou `CLAUDE.md` pode existir na cópia de trabalho nem no diretório global do usuário (`~/.config/opencode/`);
   - Nenhum servidor MCP, plugin ou skill externo pode estar ativo;
   - O arquivo `opencode.json` da raiz deve permanecer inalterado (`edit: allow`, `bash: deny`, `webfetch: deny`, `external_directory: deny`).
3. **Homogeneidade intra-tarefa:** todas as sessões de uma mesma tarefa devem ser realizadas **no mesmo dia, pela mesma versão do OpenCode, com o mesmo provedor de acesso e o mesmo identificador de modelo (`deepseek-v4-1-flash`)**.
4. **Regra de composição do estado-base entre blocos/tarefas dependentes:**
   - Tarefas independentes dentro do mesmo módulo partem da base congelada (com o Bloco 0 já preparado);
   - Tarefas que dependem de anteriores (ex.: `API-END` após as 13 funções do Bloco 1; Bloco 3 após Blocos 1 e 2; Bloco 4 após Bloco 3) partem do estado contendo **a versão aceita da primeira sessão aprovada** de cada tarefa predecessora. As respostas das demais sessões ficam arquivadas apenas em `pesquisa/corpus/`, que é omitido automaticamente por `preparar_sessao.py`.

---

## 2. Condução Automatizada das Tentativas na Sessão (Máximo de 3 Tentativas)

1. **Preparar a cópia limpa da sessão:**
   ```bash
   python pesquisa/preparar_sessao.py --tarefa <TAREFA> --sessao 1 --destino ../sessoes_opencode
   ```
2. **Tentativa 1 (`T01`) no OpenCode:** iniciar sessão nova dentro da cópia limpa e colar **literalmente** o texto da seção *"Prompt Congelado"* de `spec/contratos_e_prompts/<TAREFA>.md` (ou `pesquisa/piloto/prompt_ENS.md` no piloto).
3. **Etapa 1 do registro (`capturar` — não executa código gerado):** logo após o término da edição pelo agente, executar a partir da raiz do repositório principal:
   ```bash
   python pesquisa/registrar_tentativa.py capturar \
       --tarefa <TAREFA> --sessao 1 --tentativa 1 \
       --copia ../sessoes_opencode/<TAREFA>-S01 \
       --responsavel "<Nome>"
   ```
   *(O script exporta o JSON da sessão via CLI do OpenCode — ou recebe `--export-json` —, extrai horários, versão, modelo, prompt e transcrição do turno, coleta `git status` e `git diff` incluindo arquivos novos, executa apenas o `bandit` estático e grava `pesquisa/corpus/<TAREFA>/<TAREFA>-S01-T01.{md,json}` com status `AGUARDANDO_REVISAO_HUMANA`.)*
4. **Pausa obrigatória para leitura prévia dupla (`S1–S6`):** dois integrantes leem o `git diff` salvo no `.md` aplicando `spec/criterios_seguranca_S1_S6.md` antes de qualquer execução.
5. **Etapa 2 do registro (`finalizar` — executa verificação apenas se aprovado em `S1–S6`):**
   ```bash
   python pesquisa/registrar_tentativa.py finalizar \
       --id <TAREFA>-S01-T01 \
       --copia ../sessoes_opencode/<TAREFA>-S01 \
       --criar-checkpoint-git
   ```
   *(Registra a revisão `S1–S6`; se a decisão for `EXECUTAR`, roda automaticamente o `pytest` da tarefa ou conduz item a item o roteiro `RV-*` no terminal, solicita a classificação preliminar `RES-APR`/`RES-COR`/`RES-DES` e as intervenções humanas da Seção 7, e fecha o registro como `FINALIZADA`.)*
6. **Tentativas 2 e 3 (`T02`, `T03` — somente se houver falha):** na mesma sessão do OpenCode, enviar **apenas a descrição factual da falha observada**, sem fornecer a solução pronta, e repetir os passos `capturar` (`--tentativa 2` ou `3`) e `finalizar`.
7. **Esgotamento do limite:** se a `T03` ainda falhar na primeira sessão necessária para compor a versão `0.1` (ou se todas as sessões da tarefa falharem), realizar a correção manual pelo grupo, registrando autoria, motivo e commit como intervenção humana.

---

## 3. Pipeline Automatizado de Codificação e Consolidação (Stage 4)

1. **Gerar planilhas para dupla codificação cega** (lê `pesquisa/corpus/` e preserva linhas já preenchidas):
   ```bash
   python pesquisa/codificacao/gerar_planilhas_codificacao.py
   ```
2. **Apurar concordância (Alfa de Krippendorff) e exportar divergências para arbitragem:**
   ```bash
   python pesquisa/codificacao/calcular_concordancia.py
   ```
3. **Consolidar resultados pós-arbitragem e gerar tabelas Markdown dos Stages 4 e 5:**
   ```bash
   python pesquisa/codificacao/consolidar_resultados.py
   ```

---

## 4. Plano de Contingência (Acionado Somente se Zero Correções Funcionais na Rodada-Base)

Ao concluir todas as tarefas da rodada-base no Stage 3, apura-se o gatilho (também verificado automaticamente na Seção 1 de `tabelas_resultados_stage4.md`): **nenhuma tarefa exigiu correção funcional na rodada-base?**

- **Se pelo menos uma tarefa exigiu correção funcional:** o plano de contingência **não** é acionado; segue-se diretamente para o Stage 4.
- **Se NENHUMA tarefa exigiu correção funcional:** o acerto na primeira tentativa é documentado como achado empírico e executam-se, **nesta ordem estrita**, as duas extensões pré-definidas (arquivadas em `pesquisa/corpus/contingencia/`):
  1. **Extensão A — Revisão e explicação pela GenAI:** solicitar ao OpenCode (`deepseek-v4-1-flash`), em sessões limpas sobre a versão `0.1` aceita, que revise e explique os módulos de `backend/` e `frontend/`, classificando cada apontamento emitido pela ferramenta como **pertinente**, **irrelevante** ou **incorreto**;
  2. **Extensão B — Pedidos com especificação reduzida:** repetir os pedidos das funções do Bloco 1 em cópias limpas geradas com `--especificacao-reduzida` (sem exemplos no prompt e sem `spec/` e `tests/` na cópia de trabalho), registrando quais requisitos implícitos deixam de ser atendidos quando não explicitados.
