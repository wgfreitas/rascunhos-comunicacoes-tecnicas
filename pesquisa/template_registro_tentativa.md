# Registro de Tentativa — `<TAREFA>-S00-T00`

## 1. Identificação e Controle de Protocolo

- **ID da tentativa:** `<TAREFA>-S00-T00` *(ex.: PRZ-S01-T01, UI-LAY-S01-T01 ou ENS-S01-T01)*
- **Bloco:** `<B0-Infraestrutura | B1-Backend | B2-Interface | B3-Integracao | B4-Testes | Piloto>`
- **Tarefa:** `<INF-APP|INF-SCH|INF-UI|NOR|VAL|PRZ|MSG|CAR|MAR|GER|PON|EXP|MKD|HTM|PDF|NOM|API-END|UI-LAY|UI-FRM|UI-PRV|UI-EXP|INT-GER|INT-DWN|INT-SES|TST-API|TST-E2E|ENS>`
- **Sessão (`1` a `5`, ou `1` a `3` conforme decisão pós-piloto):** `1`
- **Tentativa na sessão (`1` a `3`):** `1`
- **Integrante responsável:** `<Nome>`
- **Data:** `AAAA-MM-DD`
- **Tempo da tentativa:** início `HH:MM` | fim `HH:MM` | duração `__ min`
- **Ferramenta e versão:** `OpenCode — v<versão>`
- **Provedor de acesso:** `<ex.: DeepSeek API oficial / OpenRouter / outro fixado pelo grupo>`
- **Modelo selecionado / informado pela ferramenta:** `deepseek-v4-1-flash` *(ou registrar se não identificado)*
- **Estado do repositório no início da sessão (commit/tag base):** `<ex.: v0.0-stage2-congelado ou hash do commit com tarefas predecessoras aceitas>`

**Checklist de integridade e isolamento da sessão:**
- [ ] Sessão nova do OpenCode aberta em **cópia limpa do repositório** (`pesquisa/preparar_sessao.py`)
- [ ] Ausência confirmada de `AGENTS.md` (na cópia de trabalho e na configuração global do usuário)
- [ ] Ausência confirmada de servidores MCP, plugins e skills ativos
- [ ] Arquivo `opencode.json` intacto (`edit: allow`, `bash: deny`, `webfetch: deny`, `external_directory: deny`)
- [ ] Mesmo dia, mesma versão do OpenCode, mesmo provedor e mesmo modelo das demais sessões desta tarefa
- [ ] Apenas dados fictícios na cópia de trabalho (sem credenciais nem dados institucionais)

---

## 2. Pedido e Contexto Fornecido

- **Origem do pedido:** `<Prompt congelado em spec/contratos_e_prompts/<TAREFA>.md (Tentativa 1) OU descrição factual da falha observada (Tentativas 2–3)>`
- **Arquivos-alvo esperados:** `<ex.: backend/validacao.py OU frontend/ui.js>`
- **Estado/contexto inicial da cópia de trabalho:** `<Base congelada OU base congelada + 1ª sessão aceita das tarefas [...]>`

```text
[COLAR AQUI O TEXTO EXATO ENVIADO AO OPENCODE]
```

---

## 3. Resposta Original da GenAI (Transcrição e Alterações nos Arquivos)

> *Importante: capturar imediatamente após o término da resposta do OpenCode, antes de qualquer edição manual ou execução.*

### 3.1. Transcrição integral da sessão no OpenCode

````text
[COLAR AQUI A TRANSCRIÇÃO COMPLETA DA RESPOSTA DO AGENTE]
````

### 3.2. Arquivos modificados (`git status --short` e `git diff` completo)

````diff
[COLAR AQUI A SAÍDA INTEGRAL DE `git diff` NA CÓPIA DE TRABALHO]
````

---

## 4. Decisão de Executar (Leitura Prévia e Segurança)

- **Revisor 1:** `<Nome>`
- **Revisor 2:** `<Nome>`
- **Leitura prévia integral do `git diff` concluída antes de qualquer execução?** `<Sim / Não>`
- **O agente modificou apenas o(s) arquivo(s)-alvo permitido(s) pela tarefa?** `<Sim / Não — detalhar>`

| Critério | Resultado | Observação / Trecho acionado |
| --- | --- | --- |
| **S1** — Comandos do sistema, código dinâmico (`eval`/`exec`/`Function`) ou `pickle` | `[ ] OK  [ ] Bloqueado` | |
| **S2** — Rede além de `localhost` (página ↔ API local) ou recurso/CDN externo | `[ ] OK  [ ] Bloqueado` | |
| **S3** — Acesso a arquivos fora da pasta do projeto / `tmp_path` | `[ ] OK  [ ] Bloqueado` | |
| **S4** — Pacote/biblioteca fora de `spec/pacotes_aprovados.md` | `[ ] OK  [ ] Bloqueado` | |
| **S5** — Leitura de variáveis de ambiente, credenciais ou segredos embutidos | `[ ] OK  [ ] Bloqueado` | |
| **S6** — Trecho não explicável / ofuscado / codificado | `[ ] OK  [ ] Bloqueado` | |
| **Bandit** (`bandit -r backend/ tests/ -ll`) *(N/A se tarefa puramente HTML/CSS/JS)* | `[ ] 0 alertas M/A  [ ] Alerta  [ ] N/A (Web)` | `<colar saída se houver alerta>` |

- **Decisão de execução:** `<EXECUTAR / NÃO EXECUTAR>`
- **Justificativa (obrigatória se houver bloqueio ou exceção formal ao Bandit):** `<texto>`

---

## 5. Resultado da Verificação (Testes Automatizados ou Roteiro)

- **Mecanismo principal da tarefa:** `[ ] pytest` | `[ ] Roteiro de verificação (spec/roteiros_verificacao.md)`
- **Resultado no `pytest` (quando aplicável):** `<Não aplicável / Não executado / Passou (X/X) / Falhou (Y/X)>`
- **Resultado no Roteiro `RV-<TAREFA>` (quando aplicável):** `<Não aplicável / Não executado / Passou (X/X itens) / Falhou (itens ...)>`

```text
[COLAR AQUI A SAÍDA DO PYTEST OU OS ITENS MARCADOS DO ROTEIRO RV-<TAREFA>]
```

- **Trabalho de verificação realizado (preencher SEMPRE, mesmo sem erro):** `<Ex.: leitura prévia dupla do diff, conferência S1–S6 em Python/JS, execução do Bandit, execução de N casos parametrizados no pytest ou execução dos X itens do roteiro no navegador local.>`

---

## 6. Decisão Final sobre a Tentativa

- **Classificação preliminar da tentativa:** `[ ] RES-APR (Aproveitada sem alteração funcional)` | `[ ] RES-COR (Corrigida)` | `[ ] RES-DES (Descartada)`
- **Ligação com contribuição/limitação:**
  - *Contribuição observada:* `<trecho/arquivo aceito, base aproveitada ou "Nenhuma">`
  - *Limitação observada:* `<teste ou item do roteiro falho, critério violado, motivo do descarte ou "Nenhuma">`
- **Justificativa da decisão:** `<explicar objetivamente por que foi aceita, encaminhada para T02/T03, corrigida manualmente ou descartada>`
- **Commit / versão no Git (se incorporada ao ramo principal para compor a v0.1):** `<hash, tag ou "Arquivada apenas no corpus (sessão de repetição)">`

---

## 7. Intervenções Humanas (Unidades de Registro para Análise de Conteúdo)

> Registre *cada* ação humana entre a resposta do agente e a decisão final (incluindo a verificação pura quando não houver erro). Cada linha abaixo corresponde a uma Unidade de Registro em `pesquisa/codificacao/`.

| ID da Intervenção | Autoria | Tipo de ação | Descrição objetiva do ocorrido / Motivo | Versão (antes → depois) |
| --- | --- | --- | --- | --- |
| `<TAREFA>-S00-T00-I01` | `<Nomes>` | `<Verificar / Esclarecer pedido / Corrigir / Reescrever / Descartar / Decidir alternativa>` | `<descrever de forma clara e factual>` | `<ex.: diff bruto T01 → aceita>` |
| `<TAREFA>-S00-T00-I02` | | | | |
