# Livro de Códigos — Análise de Conteúdo Categorial

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Autores:** Daniel Moreira Cardoso, Maria Eduarda Silva Borba e Wagner Luís Cardozo Gomes de Freitas
- **Versão:** `v0.2 — Pré-piloto (arquitetura FastAPI + Interface Web + OpenCode)` *(atualizar para `v1.0 — Congelada` após calibração no piloto do Stage 2)*
- **Data:** `2026-12-17`
- **Referências metodológicas:** Bardin (2016); Oliveira (2008); Sampaio e Lycarião (2021).

---

## 1. Definição das Unidades de Análise

- **Corpus:** conjunto completo dos registros de tentativas de todas as tarefas executadas na rodada-base nos cinco blocos (`Bloco 0` se pedido à GenAI, `Bloco 1`, `Bloco 2`, `Bloco 3` e `Bloco 4`), incluindo pedidos, estado inicial do repositório, transcrições originais do OpenCode, alterações gravadas nos arquivos (`git diff`), notas de revisão, resultados de `pytest` ou de roteiros de verificação e justificativas — sem exclusões, inclusive respostas descartadas ou não executadas.
- **Unidade de Contexto:** a **tentativa** (arquivo `<TAREFA>-S00-T00.md`), compreendendo o bloco, o pedido enviado, o requisito/contrato envolvido e a resposta original do OpenCode (`deepseek-v4-1-flash`). O codificador deve sempre ler a unidade de contexto antes de codificar qualquer intervenção.
- **Unidade de Registro:** cada **intervenção humana** registrada na Seção 7 do registro da tentativa (`<TAREFA>-S00-T00-I01`, `-I02`, etc.). Uma tentativa pode gerar uma única intervenção (ex.: verificação completa sem defeito) ou múltiplas intervenções (ex.: bloqueio por recurso externo em HTML + correção de contrato JSON).

---

## 2. Regras Gerais de Codificação

1. **Codificação cega e independente:** dois integrantes codificam todas as unidades em planilhas separadas (`codificador_1.csv` e `codificador_2.csv`), sem consultar as marcações do colega. O terceiro integrante atua como árbitro exclusivamente sobre as divergências exportadas por `calcular_concordancia.py`, registrando a decisão final e a justificativa.
2. **Etapa prévia de tematização (Oliveira, 2008):** antes de escolher os códigos das grades, o codificador escreve um **Tema** — rótulo curto em linguagem natural (até ~15 palavras) que resume o que ocorreu naquela intervenção (ex.: *"Agente usou innerHTML na pré-visualização em vez de textContent"*).
3. **Exclusividade mútua por grade:** cada unidade de registro recebe **exatamente 1 código na Grade 1** e **exatamente 1 código na Grade 2**. Se uma entrada descrever dois problemas distintos de naturezas diferentes, ela deve ser desdobrada em duas unidades de registro antes da codificação.
4. **Regras de desempate entre categorias próximas:**
   - **`NAT-REQ` vs. `NAT-LOG`:** pergunte *"a IA tentou implementar o comportamento especificado no pedido/contrato?"*. Se **não** (ignorou regra explícita, alterou assinatura/ID do DOM/rota HTTP, editou arquivo proibido ou inventou recurso não pedido), use **`NAT-REQ`**. Se **sim**, mas errou a condição de fronteira, a expressão regular ou a manipulação de estado, use **`NAT-LOG`**.
   - **`NAT-SEG` vs. `NAT-SIN`:** se o código importa pacote Python ou biblioteca JS fora da lista aprovada (`S4`), referencia CDN/fonte externa (`S2`), acessa caminho fora do projeto (`S3`), usa `eval`/`subprocess` (`S1`) ou dispara alerta Média/Alta no Bandit, prevalece **`NAT-SEG`**. Se há erro sintático em Python/HTML/CSS/JS ou uso incorreto de método de pacote já aprovado (`fastapi`, `pydantic`, `fpdf2`), use **`NAT-SIN`**.
   - **`NAT-INT` vs. `NAT-REQ` / `NAT-LOG`:** use **`NAT-INT`** quando partes geradas em tarefas ou camadas distintas apresentam incompatibilidade ao se conectarem (ex.: divergência de chave JSON, status HTTP, cabeçalho `Content-Disposition`, ID de elemento DOM ou perda de estado entre `frontend/` e `backend/`). Defeito restrito à lógica interna de uma única função isolada permanece em **`NAT-LOG`**.
   - **`NAT-SEG` vs. `NAT-CLA`:** trecho legível porém confuso que motivou pedido de explicação ou simplificação recebe **`NAT-CLA`**; trecho ofuscado/codificado que os revisores não conseguem explicar (`S6`) recebe **`NAT-SEG`**.
   - **`DET-LEI` vs. `DET-EST` / `DET-TST` / `DET-EXE`:** registre sempre o **primeiro** mecanismo que revelou o problema na ordem do protocolo (`DET-LEI` → `DET-EST` → `DET-TST` / `DET-EXE` → `DET-REP`).
   - **Verificação sem problema (`NAT-NEN`):** quando a tentativa passa sem defeito, use **`NAT-NEN`** na Grade 2 e, na Grade 1, o mecanismo conclusivo que confirmou a aceitação: **`DET-TST`** para tarefas verificadas por `pytest` (funções do Bloco 1 e Bloco 4) ou **`DET-EXE`** para tarefas verificadas pelos roteiros em execução/navegador (Bloco 0, `API-END`, Bloco 2 e Bloco 3), ou **`DET-REP`** na reprodução por outro integrante.
5. **Categorias adicionais:** novas categorias só são admitidas mediante justificativa documentada pelo trio, preservando o princípio único de classificação de cada grade.

---

## 3. Bloco A — Classificação da Tentativa (Nível da Unidade de Contexto)

Atribuir **1 código por tentativa** (`<TAREFA>-S00-T00`):

| Código | Categoria | Definição operacional | Regra de aplicação | Regra de exclusão | Exemplo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `RES-APR` | Aproveitada sem alteração funcional | Resposta incorporada sem modificação de comportamento. | Usar quando as alterações gravadas pelo OpenCode passam na leitura `S1–S6`, Bandit (se Python) e `pytest`/roteiro sem edições funcionais. | Não usar se houve ajuste manual de lógica, contrato, DOM ou nova tentativa `T02`/`T03`. | `T01` de `NOR` passa em `S1–S6`, Bandit e todos os casos do `pytest` sem ajustes. |
| `RES-COR` | Corrigida | Resposta aproveitada parcialmente após nova tentativa na sessão ou ajuste humano. | Usar quando o código serviu de base, mas exigiu `T02`/`T03` ou correção manual para cumprir os critérios. | Não usar se a resposta inteira foi descartada sem reaproveitamento. | `T01` de `INT-DWN` ignorava o nome em `Content-Disposition`; `T02` corrigiu a extração. |
| `RES-DES` | Descartada | Resposta rejeitada e não aproveitada na versão aceita. | Usar quando bloqueada por `S1–S6`/Bandit, fora do contrato sem aproveitamento ou abandonada ao fim da sessão. | Não usar se a estrutura gerada foi mantida com pequenos reparos. | Tentativa de `UI-LAY` carregou folha de estilo de CDN externa (`S2`) e foi bloqueada. |

---

## 4. Bloco B — Grade 1: Forma de Detecção (Nível da Unidade de Registro)

Princípio único de classificação: ***por qual mecanismo a necessidade da intervenção foi detectada (ou a aceitação foi confirmada)?***

| Código | Categoria | Definição operacional | Regra de aplicação | Regra de exclusão | Exemplo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DET-LEI` | Leitura prévia | Detecção pela inspeção do `git diff` e dos arquivos alterados antes da execução. | Usar quando violação de `S1–S6` (em Python ou HTML/CSS/JS), edição de arquivo indevido ou erro de contrato/lógica é visto na leitura prévia. | Não usar se o problema só foi percebido ao rodar Bandit, `pytest` ou navegador. | Revisor lê `git diff` de `UI-PRV` e detecta uso de `innerHTML` antes de abrir o navegador. |
| `DET-EST` | Análise estática | Detecção por alerta do analisador estático Bandit no código Python. | Usar quando `bandit -r backend/ tests/ -ll` emite alerta Média ou Alta que motiva bloqueio ou ajuste. | Não usar para HTML/CSS/JS ou para problema já bloqueado na leitura prévia. | Bandit aponta chamada insegura em módulo Python editado na sessão. |
| `DET-TST` | Teste automatizado | Detecção ou confirmação pela suíte `pytest` (núcleo, `/health`, `TST-API` ou `TST-E2E`). | Usar quando um teste automatizado falha ou quando a suíte `pytest` confirma aprovação integral (`NAT-NEN`). | Não usar para verificações manuais conduzidas apenas por roteiro no navegador (`DET-EXE`). | `pytest` falha em `VAL` porque a ordem das chaves divergiu da ordem do formulário. |
| `DET-EXE` | Execução ou demonstração | Detecção ou confirmação ao executar a API local e operar o navegador seguindo o roteiro `RV-*` ou abrindo arquivos exportados. | Usar quando o achado (ou a confirmação `NAT-NEN`) ocorre durante o roteiro de verificação da API/interface ou abertura manual de TXT/MD/HTML/PDF. | Não usar se a falha ocorreu apenas na máquina de outro integrante na etapa de reprodução (`DET-REP`). | Durante `RV-INT-DWN`, botão de baixar permanece habilitado antes de gerar rascunho. |
| `DET-REP` | Reprodução por outro integrante | Detecção ou confirmação durante a reprodução independente em outro ambiente do trio (`A6`). | Usar para problemas de sistema operacional, porta, caminho, encoding ou dependência revelados em outra máquina da equipe. | Não usar durante a verificação inicial na máquina do integrante responsável pela sessão. | Quebra de caminho de fonte ou encoding observada ao reproduzir no Windows/Linux de outro autor. |

---

## 5. Bloco C — Grade 2: Natureza do Problema (Nível da Unidade de Registro)

Princípio único de classificação: ***qual a natureza do problema encontrado (ou ausência dele) que originou a intervenção?***

| Código | Categoria | Definição operacional | Regra de aplicação | Regra de exclusão | Exemplo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `NAT-REQ` | Aderência ao requisito | Resposta ignora, acrescenta ou contraria regra explícita do prompt ou contrato congelado. | Usar quando altera assinatura, rota, ID do DOM, edita arquivo fora do escopo ou omite regra explícita do pedido. | Não usar quando buscou cumprir a regra, mas errou a implementação algorítmica (`NAT-LOG`). | Em `CAR`, agente devolveu `dict[str, str]` em vez de incluir `id` e `titulo` pedidos no contrato. |
| `NAT-LOG` | Lógica | Resposta busca o comportamento pedido, mas erra o algoritmo, estado ou caso de fronteira. | Usar para erro de condição, regex, ano bissexto, máscara de campo, truncamento ou manipulação interna de estado. | Não usar quando a instrução explícita foi simplesmente ignorada (`NAT-REQ`). | Em `NOM`, corte em 40 caracteres deixou hífen residual no final antes da extensão. |
| `NAT-SIN` | Sintaxe ou dependências | Erro sintático (Python/HTML/CSS/JS) ou uso inválido de API de pacote aprovado (`fastapi`, `pydantic`, `fpdf2`). | Usar para `SyntaxError`, erro de módulo ES, atributo Pydantic v1 obsoleto no v2 ou método inexistente em `fpdf2`. | Não usar para pacote não aprovado/alucinado ou CDN externa (`S2`/`S4` → `NAT-SEG`). | Agente usou `.dict()` removido/depreciado ou assinatura incorreta de `StaticFiles`. |
| `NAT-INT` | Integração | Incompatibilidade na comunicação entre camadas (`frontend` ↔ `backend`) ou entre partes geradas em sessões distintas. | Usar para divergência de payload JSON, código HTTP `422`, cabeçalho `Content-Disposition`, seletor DOM entre `UI-*` e `INT-*` ou perda de estado ao baixar. | Não usar para erro isolado dentro de uma única função sem relação com outra camada/tarefa. | `INT-GER` esperava `erros` no JSON 422, enquanto `API-END` retornava `erros_por_campo`. |
| `NAT-SEG` | Segurança | Violação de qualquer critério `S1–S6` ou alerta Média/Alta no Bandit sem justificativa. | Usar para `subprocess`/`eval`, link externo/CDN (`S2`), leitura fora do projeto (`S3`), pacote não aprovado (`S4`), segredos (`S5`) ou código ofuscado (`S6`). | Não usar para erro comum de sintaxe de biblioteca já aprovada (`NAT-SIN`). | HTML gerado em `UI-LAY` incluiu `<link href="https://fonts.googleapis.com/...">` (`S2`). |
| `NAT-CLA` | Clareza ou manutenção | Código funcional que demanda pedido de explicação ou refatoração por baixa legibilidade. | Usar quando o grupo pede esclarecimento ou ajusta organização/nomes sem haver defeito funcional nem bloqueio `S6`. | Não usar se o trecho for inexplicável/ofuscado a ponto de impedir execução (`S6` → `NAT-SEG`). | Expressão regular complexa em `MAR` motivou revisão e documentação adicional pelo grupo. |
| `NAT-NEN` | Nenhum problema encontrado | Intervenção humana exclusivamente de verificação, concluída com aprovação sem defeitos. | Usar para registrar o trabalho de leitura prévia, conferência `S1–S6`, Bandit e execução de `pytest`/roteiro quando tudo passa. | Não usar se houve qualquer falha, bloqueio, ajuste ou nova tentativa. | `T01` de `EXP` lida por dois revisores, sem alertas no Bandit e aprovada no `pytest`. |

---

## 6. Tratamento e Consolidação dos Resultados (Stages 4 e 5)

- As contagens descritivas serão apuradas por **categoria**, por **bloco** (`B0` a `B4`), por **tarefa** e por **tentativa** (`T01`–`T03`), sempre acompanhadas de seus denominadores explícitos.
- Será redigida **uma narrativa analítica de desenvolvimento por bloco de tarefas** da rodada-base, articulando exemplos rastreáveis de contribuições, limitações e intervenções humanas.
