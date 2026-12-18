# Guia Prático Passo a Passo — Piloto (`ENS`) e Execução do Stage 3

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas (TCC — AKCIT / UFG)
- **Autores:** Daniel Moreira Cardoso, Maria Eduarda Silva Borba e Wagner Luís Cardozo Gomes de Freitas
- **Ferramenta e modelo da pesquisa:** `OpenCode` + `DeepSeek-V4.1-Flash` (`deepseek-v4-1-flash`)
- **Objetivo deste guia:** Explicar em linguagem direta, sem jargão desnecessário, onde rodar cada comando, como testar o ciclo completo no **Piloto (`ENS`)** e como executar todas as sessões do **Stage 3** até a versão `0.1` do protótipo.

---

## 1. O Conceito Mais Importante: Os Dois Lugares no Computador

Quase toda dúvida operacional no Stage 3 desaparece quando você separa mentalmente **duas pastas** e usa **dois terminais** abertos lado a lado:

```text
~/dev/projects/python-projects/
│
├── rascunhos-comunicacoes-tecnicas/        <-- PASTA A: REPOSITÓRIO PRINCIPAL (Terminal 1, com .venv ativo)
│   ├── .venv/                                  • Conectada ao GitHub (ramo main)
│   ├── backend/  frontend/  tests/  spec/      • Onde você roda preparar_sessao.py e registrar_tentativa.py
│   └── pesquisa/corpus/                        • Onde todos os registros (.md e .json) ficam guardados
│                                               • ATENÇÃO: NUNCA abra o OpenCode aqui dentro!
│
└── sessoes_opencode/                       <-- PASTA B: CÓPIAS LIMPAS DE SESSÃO (Terminal 2, para o OpenCode)
    ├── ENS-S01/                                • Criadas automaticamente pelo preparar_sessao.py
    ├── NOR-S01/                                • Cada pasta é uma "caixa de areia" isolada para 1 sessão
    ├── NOR-S02/                                • É SOMENTE aqui dentro que você abre o OpenCode
    └── ...                                     • Nunca é enviada diretamente ao GitHub
```

### Por que fazemos 5 (ou 3) sessões da mesma tarefa se o sistema só precisa de 1 código?

1. **Para a pesquisa científica (variação da IA):** todas as sessões (`S01`, `S02`, `S03`...) geram arquivos de registro permanentes dentro de `pesquisa/corpus/<TAREFA>/` no Repositório Principal. Nenhuma tentativa é apagada do corpus — nem as que falham, nem as repetidas.
2. **Para construir o software (`versão 0.1`):** quando terminar as sessões de uma tarefa (por exemplo, `NOR-S01` a `NOR-S05`), você pega o código gerado **apenas da primeira sessão cuja resposta foi aceita** (normalmente a `S01`, ou a `S02` caso a `S01` tenha falhado) e copia essa função/arquivo para o **Repositório Principal**. O código das demais sessões (`S02` a `S05`) já ficou documentado no `git diff` dentro de `pesquisa/corpus/NOR/` e não vai para o `backend/` principal.

---

## 2. Publicação Pré-Piloto no GitHub (Antes do Congelamento Final)

Se o grupo deseja compartilhar o repositório no GitHub **antes** do piloto para que os três integrantes testem o ensaio `ENS` no mesmo estado:

### Passo 2.1 — Quem cria o repositório inicial (Wagner)

```bash
# 1. Entrar no Repositório Principal com o .venv ativado
cd ~/dev/projects/python-projects/rascunhos-comunicacoes-tecnicas
source .venv/bin/activate

# 2. (Opcional) Copiar este guia para a pasta docs/ do projeto para os colegas receberem juntos
# cp ~/CAMINHO/guia_passo_a_passo_piloto_e_stage3.md docs/

# 3. Validar rapidamente saúde do Bloco 0 e análise estática
pytest tests/test_health.py
bandit -r backend/ tests/ pesquisa/ -ll

# 4. Inicializar o Git e enviar um commit inicial de pré-piloto (AINDA SEM a tag congelada)
git init -b main
git add .
git commit -m "chore(stage2): preparacao pre-piloto ENS e guia operacional"
git remote add origin git@github.com:wgfreitas/NOME_DO_NOVO_REPO.git
git push -u origin main
```

### Passo 2.2 — Como os colegas (Daniel e Maria Eduarda) preparam suas máquinas

```bash
cd ~/dev/projects/python-projects
git clone git@github.com:wgfreitas/NOME_DO_NOVO_REPO.git rascunhos-comunicacoes-tecnicas
cd rascunhos-comunicacoes-tecnicas

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

pytest tests/test_health.py
```

### Passo 2.3 — Congelamento oficial do Stage 2 (LOGO APÓS concluir o piloto `ENS`)

Depois que o trio testar o piloto `ENS`, medir o tempo médio de uma sessão e preencher `pesquisa/decisao_escopo_pos_piloto.md` (e atualizar o cabeçalho de `pesquisa/livro_de_codigos.md` para `v1.0 — Congelada`):

```bash
cd ~/dev/projects/python-projects/rascunhos-comunicacoes-tecnicas
git add .

# Se houve alteração em arquivos (ex.: decisao_escopo_pos_piloto.md e livro_de_codigos.md):
git commit -m "chore(stage2): base congelada, contratos, bloco 0 e automacao de pesquisa"

# (Observação: caso nenhum arquivo tenha mudado desde o commit anterior e você queira registrar
# exatamente essa mensagem no ponto da tag sem reescrever histórico já clonado pelos colegas,
# adicione --allow-empty ao comando git commit acima.)

git tag -a v0.0-stage2-congelado -m "Stage 2 congelado apos piloto ENS"
git push origin main
git push origin v0.0-stage2-congelado
```

---

## 3. Simulação Completa do Piloto (`ENS`) — Teste o Ciclo Hoje

A tarefa `ENS` (`padronizar_protocolo`, em `pesquisa/piloto/ensaio.py`) não faz parte do produto web: ela existe exclusivamente para vocês treinarem o procedimento sem "queimar" nenhuma tarefa real da rodada-base e para cronometrarem quanto tempo leva uma sessão completa.

Anote o horário em que começar o Passo 1 e o horário em que terminar o Passo 5 — essa diferença em minutos é o tempo real da sessão para preencher `pesquisa/decisao_escopo_pos_piloto.md`.

### Passo 1 — Criar a cópia limpa da sessão (`Terminal 1`, no Repositório Principal)

```bash
cd ~/dev/projects/python-projects/rascunhos-comunicacoes-tecnicas
source .venv/bin/activate

python pesquisa/preparar_sessao.py \
    --tarefa ENS \
    --sessao 1 \
    --destino ../sessoes_opencode
```

**Saída esperada no terminal:**
```text
[OK] Cópia limpa preparada em: /home/wf/dev/projects/python-projects/sessoes_opencode/ENS-S01
[OK] Bloco: PILOTO | Tarefa: ENS | Sessão: S01
[PROMPT] Consulte: pesquisa/piloto/prompt_ENS.md
[APÓS A RESPOSTA DO OPENCODE] Capture automaticamente sem executar o código gerado:
  python pesquisa/registrar_tentativa.py capturar --tarefa ENS --sessao 1 --tentativa 1 --copia /home/wf/dev/projects/python-projects/sessoes_opencode/ENS-S01 --responsavel "<SeuNome>"
```

### Passo 2 — Abrir o OpenCode na cópia limpa e enviar o prompt (`Terminal 2`)

1. No `Terminal 1` (ou no editor), abra `pesquisa/piloto/prompt_ENS.md` e copie **apenas o conteúdo dentro do bloco ` ```text ... ``` `** (de `Edite exclusivamente a função...` até `-> Saída: lança ValueError`).
2. No `Terminal 2`, entre na **cópia limpa** recém-criada e inicie o OpenCode:
   ```bash
   cd ~/dev/projects/python-projects/sessoes_opencode/ENS-S01
   opencode
   ```
3. Confirme na barra do OpenCode que o modelo ativo é `deepseek-v4-1-flash`, cole o prompt congelado e pressione `Enter`.
4. O agente vai ler `pesquisa/piloto/ensaio.py` e gravar a implementação de `padronizar_protocolo` (note que ele **não** conseguirá rodar `bash` nem `pytest` sozinho porque `opencode.json` bloqueia `bash: deny` por segurança).
5. Assim que o agente terminar de responder, **não rode nenhum teste manualmente ainda**. Volte ao `Terminal 1`.

### Passo 3 — Capturar automaticamente a tentativa SEM executar o código (`Terminal 1`)

No `Terminal 1` (ainda na raiz do Repositório Principal, com `.venv` ativo), rode:

```bash
python pesquisa/registrar_tentativa.py capturar \
    --tarefa ENS \
    --sessao 1 \
    --tentativa 1 \
    --copia ../sessoes_opencode/ENS-S01 \
    --responsavel "Wagner"
```

**O que acontece automaticamente:**
- O script exporta o JSON bruto da sessão do OpenCode para `pesquisa/corpus/ENS/ENS-S01-T01_opencode_raw.json`, extrai horários, duração, versão, provedor, modelo, prompt e transcrição;
- Coleta `git status` e `git diff` de `../sessoes_opencode/ENS-S01`;
- Executa apenas o analisador estático `bandit` (que lê a árvore sintática sem importar nem executar o código da IA);
- Cria `pesquisa/corpus/ENS/ENS-S01-T01.md` e `ENS-S01-T01.json` com status `AGUARDANDO_REVISAO_HUMANA`.

*(Dica de contingência: caso em alguma máquina a CLI `opencode session list` não localize a sessão automaticamente, basta exportar manualmente no Terminal 2 com `opencode session list` + `opencode session export <ID> > /tmp/sessao.json` e passar `--export-json /tmp/sessao.json` no comando `capturar`.)*

### Passo 4 — Pausa Obrigatória: Leitura Prévia Dupla (`S1–S6`)

Antes de rodar o Passo 5:
1. Dois integrantes do trio abrem `pesquisa/corpus/ENS/ENS-S01-T01.md` e leem a **Seção 3.2 (`git diff`)**.
2. Conferem os 6 critérios de bloqueio (`spec/criterios_seguranca_S1_S6.md`):
   - **S1:** não usou `os.system`, `subprocess`, `eval`, `exec`, `pickle`?
   - **S2:** não abriu conexão de rede nem referenciou URL externa?
   - **S3:** não leu/gravou caminho fora da pasta do projeto?
   - **S4:** importou apenas biblioteca-padrão (ex.: `re`), sem pacotes externos?
   - **S5:** não leu `os.environ` nem embutiu segredos?
   - **S6:** os dois revisores conseguem explicar o que cada linha faz?
3. Conferem também na mensagem do `capturar` se o **Bandit** acusou `0 alertas de severidade Média ou Alta` e se o agente editou **apenas** `pesquisa/piloto/ensaio.py`.

### Passo 5 — Finalizar a tentativa e executar o `pytest` automaticamente (`Terminal 1`)

Com o aval dos dois revisores, rode no `Terminal 1`:

```bash
python pesquisa/registrar_tentativa.py finalizar \
    --id ENS-S01-T01 \
    --copia ../sessoes_opencode/ENS-S01 \
    --criar-checkpoint-git
```

**Exemplo real do diálogo interativo que aparecerá no terminal (basta pressionar `Enter` quando o valor sugerido entre colchetes `[...]` já estiver correto):**

```text
Nome do Revisor 1 [Wagner]:
Nome do Revisor 2: Daniel
Decisão de execução após leitura prévia (EXECUTAR / NAO_EXECUTAR) [EXECUTAR]:
Justificativa da decisão de execução [Nenhum critério S1–S6 acionado na leitura prévia dupla.]:

[PYTEST] Passou (16/16)
Resumo do trabalho de verificação realizado [Leitura prévia dupla do git diff (Wagner e Daniel), conferência S1–S6, Bandit (0 alertas de severidade Média ou Alta.) e verificação via pytest: Passou (16/16).]:
Classificação preliminar (RES-APR / RES-COR / RES-DES) [RES-APR]:
Contribuição observada [Implementação aceita para pesquisa/piloto/ensaio.py.]:
Limitação observada [Nenhuma]:
Justificativa da decisão final [Aprovada integralmente na revisão S1–S6 e em pytest: Passou (16/16) sem alterações funcionais.]:
Commit/versão no Git (ou 'Arquivada apenas no corpus') [Arquivada apenas no corpus]:

--- Registro de Intervenções Humanas (opções de tipo: Verificar, Esclarecer pedido, Corrigir, Reescrever, Descartar, Decidir alternativa) ---
[I01] Autoria [Wagner, Daniel]:
[I01] Tipo de ação [Verificar]:
[I01] Descrição objetiva do ocorrido / motivo [Leitura prévia dupla do git diff...]:
[I01] Versão (antes → depois) [diff bruto T01 → aceita sem alteração funcional]:
Adicionar outra intervenção humana nesta tentativa? (s/n) [n]: n

[OK] Tentativa ENS-S01-T01 FINALIZADA com sucesso (RES-APR).
  - Registro Markdown: pesquisa/corpus/ENS/ENS-S01-T01.md
  - Metadados JSON:    pesquisa/corpus/ENS/ENS-S01-T01.json
  - Intervenções registradas: 1
```

### Passo 6 — Testar a geração das planilhas e o cálculo de concordância no Piloto

Ainda no `Terminal 1`, gere os CSVs exclusivos do piloto (separados em `pesquisa/piloto/codificacao/` para não misturar com a pasta do Stage 4):

```bash
python pesquisa/codificacao/gerar_planilhas_codificacao.py \
    --escopo piloto \
    --saida-dir pesquisa/piloto/codificacao
```

Isso criará:
- `pesquisa/piloto/codificacao/base_unidades.csv`
- `pesquisa/piloto/codificacao/codificador_1.csv`
- `pesquisa/piloto/codificacao/codificador_2.csv`

Para testar o ciclo completo da Análise de Conteúdo no piloto:
1. Dois integrantes abrem separadamente `codificador_1.csv` e `codificador_2.csv` (no LibreOffice Calc, Excel ou VS Code) e preenchem as colunas finais:
   - `classificacao_tentativa`: ex. `RES-APR`
   - `tema`: ex. `Verificação completa da função padronizar_protocolo aprovada nos 16 testes`
   - `grade1_deteccao`: ex. `DET-TST`
   - `grade2_natureza`: ex. `NAT-NEN`
2. Rodam o cálculo de concordância apontando para as planilhas do piloto:
   ```bash
   python pesquisa/codificacao/calcular_concordancia.py \
       pesquisa/piloto/codificacao/codificador_1.csv \
       pesquisa/piloto/codificacao/codificador_2.csv \
       pesquisa/piloto/codificacao/divergencias_para_arbitragem.csv
   ```
3. Se houver divergência, o 3º integrante preenche `codigo_final_arbitrado`, `arbitro` e `justificativa_arbitragem` em `divergencias_para_arbitragem.csv`, e vocês testam a consolidação:
   ```bash
   python pesquisa/codificacao/consolidar_resultados.py \
       --c1 pesquisa/piloto/codificacao/codificador_1.csv \
       --c2 pesquisa/piloto/codificacao/codificador_2.csv \
       --divergencias pesquisa/piloto/codificacao/divergencias_para_arbitragem.csv \
       --saida-csv pesquisa/piloto/codificacao/dataset_consolidado_piloto.csv \
       --saida-md pesquisa/piloto/codificacao/tabelas_piloto.md
   ```

---

## 4. Passo a Passo Completo do Stage 3 (Execução Real da Rodada-Base)

Depois que a tag `v0.0-stage2-congelado` estiver criada e publicada no GitHub, começa o **Stage 3**. Como o **Bloco 0 (`INF-APP`, `INF-SCH`, `INF-UI`) já está implementado manualmente na preparação**, a rodada-base tem **21 tarefas fixas** (mais `INT-SES` e/ou `TST-E2E` apenas se vocês marcarem como incluídas no termo pós-piloto).

### 4.1. Ordem Obrigatória e Divisão Sem Conflitos entre os 3 Integrantes

Várias tarefas editam funções diferentes **dentro do mesmo arquivo** (por exemplo, `NOR`, `VAL`, `PRZ` e `MSG` ficam todas em `backend/validacao.py`). Para dois colegas nunca editarem o mesmo arquivo ao mesmo tempo e gerarem conflito de Git, sigam esta organização por ondas:

| Onda | Frente / Integrante | Tarefas na ordem recomendada | Arquivo(s) no repositório | Depende de quê? |
| :--- | :--- | :--- | :--- | :--- |
| **Onda 1 (Paralela)** | **Integrante A** (Validação) | `NOR` → `VAL` → `PRZ` → `MSG` | `backend/validacao.py` | Apenas da base congelada |
| **Onda 1 (Paralela)** | **Integrante B** (Composição) | `CAR` → `MAR` → `GER` → `PON` | `backend/composicao.py` | Apenas da base congelada |
| **Onda 1 (Paralela)** | **Integrante C** (Exportação) | `EXP` → `MKD` → `HTM` → `PDF` → `NOM` | `backend/exportacao.py` | Apenas da base congelada |
| **Onda 2 (Paralela)** | **Integrante A** (Rotas da API) | `API-END` | `backend/rotas.py` | As 13 funções da Onda 1 já reunidas em `main` |
| **Onda 2 (Paralela)** | **Integrantes B e C** (Interface — Bloco 2) | Primeiro `UI-LAY` (`index.html` + `styles.css`); depois, em fila única no mesmo arquivo `ui.js`: `UI-FRM` → `UI-PRV` → `UI-EXP` | `frontend/index.html`, `frontend/styles.css`, `frontend/ui.js` | Apenas do Bloco 0 (já pronto na base congelada) |
| **Onda 3** | **Qualquer integrante** (Integração — Bloco 3) | Em fila única no arquivo `integracao.js`: `INT-GER` → `INT-DWN` *(→ `INT-SES` se adotada)* | `frontend/integracao.js` | Ondas 1 e 2 completas e reunidas em `main` |
| **Onda 4** | **Qualquer integrante** (Testes — Bloco 4) | `TST-API` *(e `TST-E2E` se adotada)* | `tests/test_api.py` *(e `tests/test_e2e.py`)* | Ondas 1, 2 e 3 completas e reunidas em `main` |

> **Regra importante de protocolo para cada tarefa individual:** todas as sessões de uma mesma tarefa (`S01` a `S05`, ou `S01` a `S03`) devem ser feitas **pela mesma pessoa, no mesmo dia, com a mesma versão do OpenCode, mesmo provedor e modelo `deepseek-v4-1-flash`**, partindo exatamente do mesmo commit-base.
> Portanto, se você pegou a tarefa `NOR`, crie/rode `NOR-S01`, `NOR-S02`, `NOR-S03`... **antes** de incorporar `NOR` no Repositório Principal `main` (para que `NOR-S02` não veja a resposta pronta de `NOR-S01` dentro de `backend/validacao.py`!).

---

### 4.2. Procedimento Padrão para Tarefas Verificadas por `pytest`
*(Aplica-se a: `NOR`, `VAL`, `PRZ`, `MSG`, `CAR`, `MAR`, `GER`, `PON`, `EXP`, `MKD`, `HTM`, `PDF`, `NOM`, `TST-API` e `TST-E2E`)*

Para uma tarefa `<TAREFA>` (exemplo: `NOR`):

1. **Garanta que seu Repositório Principal está atualizado (`git pull`) e limpo (`git status`).**
2. **Para cada sessão `N` (`1` até `5`, ou `1` até `3`):**
   - **a) Crie a cópia limpa da sessão `N`:**
     ```bash
     python pesquisa/preparar_sessao.py --tarefa NOR --sessao N --destino ../sessoes_opencode
     ```
   - **b) Rode o OpenCode na pasta `../sessoes_opencode/NOR-S0N`:**
     Abra `spec/contratos_e_prompts/NOR.md`, copie o texto do bloco *Prompt Congelado*, entre em `../sessoes_opencode/NOR-S0N`, abra `opencode`, cole o prompt e aguarde o término da edição. Feche o OpenCode.
   - **c) Capture sem executar (`Terminal 1` — Repositório Principal):**
     ```bash
     python pesquisa/registrar_tentativa.py capturar \
         --tarefa NOR --sessao N --tentativa 1 \
         --copia ../sessoes_opencode/NOR-S0N \
         --responsavel "<SeuNome>"
     ```
   - **d) Faça a leitura prévia dupla (`S1–S6`)** lendo o `git diff` salvo em `pesquisa/corpus/NOR/NOR-S0N-T01.md`.
   - **e) Finalize e deixe o script rodar o `pytest`:**
     ```bash
     python pesquisa/registrar_tentativa.py finalizar \
         --id NOR-S0N-T01 \
         --copia ../sessoes_opencode/NOR-S0N \
         --criar-checkpoint-git
     ```
   - **f) Passou no `pytest`?** Ótimo (`RES-APR`) — a sessão `N` acabou! Vá para a próxima sessão (`N+1`). **Falhou?** Siga a Seção 4.4 abaixo para fazer `T02` (e `T03` se necessário) dentro da mesma pasta `NOR-S0N`.
3. **Terminou todas as sessões de `NOR`? Incorpore a 1ª sessão aceita ao Repositório Principal (`main`):**
   Veja a Seção 4.5 abaixo.

---

### 4.3. Procedimento Padrão para Tarefas Verificadas por Roteiro (`RV-*`)
*(Aplica-se a: `API-END`, `UI-LAY`, `UI-FRM`, `UI-PRV`, `UI-EXP`, `INT-GER`, `INT-DWN` e `INT-SES`)*

Os passos **(a)**, **(b)**, **(c)** e **(d)** são idênticos aos da Seção 4.2. A única diferença ocorre no passo **(e)**, porque a verificação é feita com a aplicação/página aberta e conferida contra `spec/roteiros_verificacao.md`:

1. **Somente DEPOIS que os 2 revisores aprovarem a leitura prévia `S1–S6`**, suba o servidor FastAPI apontando para a **cópia limpa da sessão** (usando o `uvicorn` do `.venv` principal):
   ```bash
   # Em um terminal auxiliar com o .venv do repositório principal ativado:
   uvicorn backend.app:app --host 127.0.0.1 --port 8000 --app-dir ../sessoes_opencode/<TAREFA>-S0N
   ```
2. Abra `http://127.0.0.1:8000/` no navegador (ou teste as rotas `/api/...` no caso de `API-END`) e confira os itens do roteiro `RV-<TAREFA>` descritos em `spec/roteiros_verificacao.md` (incluindo a aba *Network/Rede* das ferramentas de desenvolvedor `F12` para confirmar zero chamadas externas).
   *(Nota para `UI-FRM`, `UI-PRV` e `UI-EXP` no Bloco 2: como a integração `integracao.js` só entra no Bloco 3, você pode testar as funções exportadas de `ui.js` diretamente no Console `F12` do navegador em `http://127.0.0.1:8000/` com `const ui = await import('/ui.js');`, chamando cada função do roteiro sobre o DOM da página!)*
3. Encerre o `uvicorn` (`Ctrl+C`) e rode o `finalizar` no `Terminal 1`:
   ```bash
   python pesquisa/registrar_tentativa.py finalizar \
       --id <TAREFA>-S0N-T01 \
       --copia ../sessoes_opencode/<TAREFA>-S0N \
       --criar-checkpoint-git
   ```
   O próprio script vai perguntar item por item do roteiro (`[UI-LAY-01] ... -> Passou? (s/n)`) e montar automaticamente a lista de verificação marcada no arquivo `.md`!

---

### 4.4. O que Fazer Quando uma Tentativa Falha? (`T02`, `T03` e Limite Manual)

Use esta tabela simples para saber exatamente como agir após `T01`:

| Situação observada em `T01` | O que responder no `finalizar` de `T01` | Próximo passo na sessão |
| :--- | :--- | :--- |
| **Código seguro e passou em tudo (`pytest` ou `RV-*`)** | `EXECUTAR` → `RES-APR` | **Sessão encerrada!** Não existe `T02` nesta sessão. Siga para a próxima sessão (`S02`...). |
| **Código seguro, mas falhou em teste ou item do roteiro** | `EXECUTAR` → `RES-COR` (sempre com `--criar-checkpoint-git`) | Reabra a **mesma sessão** do OpenCode dentro da **mesma pasta** (`../sessoes_opencode/<TAREFA>-S0N`). Envie **apenas o erro factual observado** (ex.: cole a falha do `pytest` ou diga qual item do roteiro falhou, **sem dar o código pronto**). Depois rode `capturar --tentativa 2` e `finalizar --id <TAREFA>-S0N-T02`. |
| **Código violou segurança (`S1–S6` ou Bandit Média/Alta)** | `NAO_EXECUTAR` (informando o critério bloqueado) → `RES-DES` | O código **não** é executado. Se ainda restarem tentativas na sessão (`T02`/`T03`), volte à mesma sessão do OpenCode informando qual regra de segurança foi violada (ex.: *"Remova o link externo CDN pois viola a restrição local"*) e capture como `--tentativa 2`. |
| **Tentativa `T03` também falhou (limite de 3 tentativas esgotado)** | Finalize `T03` (`RES-DES` ou `RES-COR` conforme aproveitamento) | **Pare de pedir à IA nessa sessão.** Siga para as próximas sessões (`S02`...). Se ao fim de todas as sessões **nenhuma** sessão tiver produzido código 100% funcional para compor o protótipo, um integrante corrige manualmente no Repositório Principal (`main`) e registra autoria, motivo e commit. |

> **Por que passar `--criar-checkpoint-git` no `finalizar`?**
> Porque ele cria um commit interno apenas dentro da cópia limpa `../sessoes_opencode/<TAREFA>-S0N`. Assim, se você precisar fazer a `T02`, o `git diff` capturado na `T02` mostrará com clareza cirúrgica exatamente o que o agente mudou de `T01` para `T02`!

---

### 4.5. Como Levar o Código Aceito para o Repositório Principal (`main`) após Fechar uma Tarefa

Suponha que você concluiu todas as sessões de `NOR` (`NOR-S01` até `NOR-S05`) e que a primeira sessão aprovada foi a `NOR-S01`:

1. Copie o arquivo-alvo aceito da cópia `NOR-S01` para o Repositório Principal:
   ```bash
   cd ~/dev/projects/python-projects/rascunhos-comunicacoes-tecnicas
   cp ../sessoes_opencode/NOR-S01/backend/validacao.py backend/validacao.py
   ```
   *(Atenção: como você rodou as sessões de `NOR` antes de `VAL`, `backend/validacao.py` em `NOR-S01` contém `normalizar_campo` implementada e os stubs intactos de `VAL`, `PRZ` e `MSG`. Quando depois concluir `VAL`, como as cópias de `VAL` já terão partido do estado com `NOR` pronta, `cp ../sessoes_opencode/VAL-S01/backend/validacao.py backend/validacao.py` preservará `NOR` e acrescentará `VAL` naturalmente!)*
2. Confirme no Repositório Principal que os testes de `NOR` passam e o Bandit segue limpo:
   ```bash
   pytest tests/test_validacao.py -k test_nor
   bandit -r backend/ -ll
   ```
3. Versione no Git tanto o código aceito quanto todos os registros do corpus da tarefa e envie ao GitHub para o trio:
   ```bash
   git status
   git add backend/validacao.py pesquisa/corpus/NOR/
   git commit -m "feat(B1): incorpora versao aceita de NOR e arquiva corpus das sessoes"
   git push origin main
   ```
4. Agora você já pode iniciar a próxima tarefa daquele arquivo (`VAL`), cujas cópias limpas já herdarão `NOR` pronta!

---

### 4.6. Encerramento do Stage 3 (Tag `v0.1` e Gatilho do Plano de Contingência)

Quando todas as tarefas da rodada-base (Blocos 1, 2, 3 e 4) estiverem reunidas em `main`:

1. Rode a verificação completa do produto no Repositório Principal:
   ```bash
   pytest
   bandit -r backend/ tests/ -ll
   python pesquisa/registrar_tentativa.py listar
   ```
2. Confirme que nenhuma tentativa listada ficou com status `AGUARDANDO_REVISAO_HUMANA` (todas devem estar `FINALIZADA`).
3. Marque e publique a versão `0.1` do protótipo:
   ```bash
   git tag -a v0.1 -m "Prototipo v0.1 concluido ao final da rodada-base do Stage 3"
   git push origin main
   git push origin v0.1
   ```
4. **Verifique o gatilho do Plano de Contingência (`spec/protocolo_opencode.md`):**
   - Houve **pelo menos uma** tarefa na rodada-base que precisou de `T02`, `T03`, bloqueio `S1–S6` ou ajuste manual? Se **sim** (cenário mais comum com 21+ tarefas envolvendo backend, frontend e integração), o Plano de Contingência **não** precisa ser acionado — vocês avançam direto para o **Stage 4**.
   - Absolutamente **todas** as tarefas passaram na `T01` sem nenhuma correção funcional? Se **sim**, executem as Extensões A e B descritas em `spec/protocolo_opencode.md` arquivando em `pesquisa/corpus/contingencia/`.

---

## 5. Resumo Rápido do Stage 4 (Análise de Conteúdo Automatizada)

Com o Stage 3 fechado na tag `v0.1`, o Stage 4 resume-se a três comandos em `pesquisa/codificacao/`:

```bash
# 1. Gera base_unidades.csv, codificador_1.csv e codificador_2.csv a partir de pesquisa/corpus/
python pesquisa/codificacao/gerar_planilhas_codificacao.py

# -> Dois integrantes codificam codificador_1.csv e codificador_2.csv de forma cega e independente.

# 2. Valida códigos, calcula o Alfa de Krippendorff e gera divergencias_para_arbitragem.csv
python pesquisa/codificacao/calcular_concordancia.py

# -> O 3º integrante preenche as colunas finais de arbitragem em divergencias_para_arbitragem.csv.

# 3. Gera dataset_consolidado.csv e tabelas_resultados_stage4.md prontos para o texto do TCC
python pesquisa/codificacao/consolidar_resultados.py
```

---

## 6. Cola Rápida de Bolso (Os 4 Comandos de Toda Sessão)

```bash
# [1] CRIAR CÓPIA LIMPA (no Repositório Principal, com .venv ativo)
python pesquisa/preparar_sessao.py --tarefa <TAREFA> --sessao <N> --destino ../sessoes_opencode

# [2] RODAR A IA (no Terminal 2, DENTRO da cópia limpa!)
cd ../sessoes_opencode/<TAREFA>-S0<N> && opencode

# [3] CAPTURAR SEM EXECUTAR (no Repositório Principal)
python pesquisa/registrar_tentativa.py capturar --tarefa <TAREFA> --sessao <N> --tentativa <T> \
    --copia ../sessoes_opencode/<TAREFA>-S0<N> --responsavel "<SeuNome>"

# ---> PAUSA: 2 integrantes leem o git diff em pesquisa/corpus/<TAREFA>/<TAREFA>-S0<N>-T0<T>.md (S1–S6) <---

# [4] FINALIZAR E TESTAR (no Repositório Principal)
python pesquisa/registrar_tentativa.py finalizar --id <TAREFA>-S0<N>-T0<T> \
    --copia ../sessoes_opencode/<TAREFA>-S0<N> --criar-checkpoint-git
```
