# Roteiros de Verificação (Bloco 0, `API-END`, Bloco 2 e Bloco 3)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Status:** Roteiros congelados antes da primeira sessão (`v0.0-stage2-congelado`)
- **Origem:** Seção 6.4 ("Base congelada") — um item verificável para cada critério de aceitação das tarefas avaliadas com a API em execução ou no navegador.

> **Instrução de uso:** Ao verificar uma tentativa das tarefas abaixo (após aprovação na leitura prévia `S1–S6` e no Bandit quando aplicável), execute todos os itens do roteiro correspondente e copie a tabela preenchida (`[x] Passou` / `[ ] Falhou`) para a Seção 5 do registro da tentativa (`pesquisa/corpus/<TAREFA>/`).

---

## Bloco 0 — Infraestrutura

### `RV-INF-APP` — Tarefa `INF-APP` (`backend/app.py`)
- [ ] **INF-APP-01:** `GET /health` continua respondendo HTTP `200` com `{"status": "ok"}`.
- [ ] **INF-APP-02:** O roteador `backend.rotas.router` está registrado na aplicação FastAPI sob `/api`.
- [ ] **INF-APP-03:** `GET /` serve `frontend/index.html` com HTTP `200` na mesma origem local (`http://127.0.0.1:8000/`), bem como `/styles.css` e `/api.js` sem bloquear `/health` nem `/api/*`.
- [ ] **INF-APP-04:** Requisição com JSON inválido/tipo incorreto dispara tratador customizado de `RequestValidationError` retornando HTTP `422` em português no formato `{"resumo": "...", "erros_por_campo": {...}}`.
- [ ] **INF-APP-05:** Exceção interna não tratada retorna HTTP `500` em JSON padronizado em português, sem vazar stack trace.

### `RV-INF-SCH` — Tarefa `INF-SCH` (`backend/schemas.py`)
- [ ] **INF-SCH-01:** Define `ModeloItem` (`id`, `titulo`) e `ListaModelosResponse` (`modelos`).
- [ ] **INF-SCH-02:** Define `RascunhoRequest` contemplando os 6 campos do formulário (`modelo`, `destinatario`, `ativo`, `situacao`, `acao`, `prazo` opcional) sem rejeitar campos vazios com mensagem em inglês antes da validação de negócio.
- [ ] **INF-SCH-03:** Define `RascunhoGeradoResponse` (`modelo`, `assunto`, `corpo`, `prazo_formatado`).
- [ ] **INF-SCH-04:** Define `ExportacaoRequest` (6 campos + `formato`) e `ExportacaoResultado` (`conteudo`, `nome_arquivo`, `media_type`).
- [ ] **INF-SCH-05:** Define `ErroValidacaoResponse` (`resumo: str`, `erros_por_campo: dict[str, str]`) e `ErroInternoResponse` (`resumo: str`).

### `RV-INF-UI` — Tarefa `INF-UI` (`frontend/index.html`, `frontend/styles.css`, `frontend/api.js`)
- [ ] **INF-UI-01:** `frontend/index.html` é documento HTML5 válido (`lang="pt-BR"`, `<meta charset="utf-8">`), sem qualquer URL externa (Critério S2).
- [ ] **INF-UI-02:** `frontend/styles.css` define variáveis CSS e estilos-base da identidade visual do protótipo (`spec/prototipo_visual_tela.md`), sem `@import` externo.
- [ ] **INF-UI-03:** `frontend/api.js` exporta `listarModelos()`, `gerarRascunho(dados)` e `exportarRascunho(dadosComFormato)` usando apenas caminhos relativos locais (`/api/...`).
- [ ] **INF-UI-04:** `api.js` trata respostas `200`, respostas `422` (repassando `resumo` e `erros_por_campo`), extrai o nome do arquivo de `Content-Disposition` e identifica falha de rede/conexão com o servidor local.

---

## Bloco 1 — Rotas da API

### `RV-API-END` — Tarefa `API-END` (`backend/rotas.py`)
- [ ] **API-END-01:** `GET /api/modelos` retorna HTTP `200` com os 3 modelos (`id` e `titulo`) na ordem `01`, `02`, `03`.
- [ ] **API-END-02:** `POST /api/rascunhos/gerar` com dados válidos (com e sem prazo) retorna HTTP `200` com `assunto`, `corpo` (com `NOR`, `PON` em `situacao`/`acao` e `GER`) e `prazo_formatado`.
- [ ] **API-END-03:** `POST /api/rascunhos/gerar` com campo obrigatório vazio, modelo inexistente ou prazo inválido retorna HTTP `422` com `resumo` e `erros_por_campo` ordenados pela ordem do formulário.
- [ ] **API-END-04:** `POST /api/rascunhos/exportar` retorna HTTP `200` para `txt`, `md`, `html` e `pdf`, com `Content-Type` exato e `Content-Disposition: attachment; filename="<nome_NOM>"`.
- [ ] **API-END-05:** `POST /api/rascunhos/exportar` com `formato` inválido (ex.: `"docx"`) ou campo inválido retorna HTTP `422` no esquema `ErroValidacaoResponse`.

---

## Bloco 2 — Interface Web

### `RV-UI-LAY` — Tarefa `UI-LAY` (`frontend/index.html`, `frontend/styles.css`)
- [ ] **UI-LAY-01:** Exibe cabeçalho institucional fictício e layout em duas colunas lado a lado em desktop (`>= 900px`) e responsivo em telas menores.
- [ ] **UI-LAY-02:** Coluna esquerda contém `#form-rascunho`, `#alerta-formulario`, os 6 campos com rótulos claros e IDs exatos (`#campo-modelo` a `#campo-prazo`), spans `#erro-<campo>` e `#btn-gerar`.
- [ ] **UI-LAY-03:** Coluna direita contém `#painel-previa` (`#previa-vazia`, `#previa-conteudo`, `#previa-assunto`, `#previa-corpo`, `#btn-copiar`) e `#painel-exportacao` (4 rádios `name="formato"` e `#btn-baixar` inicialmente desabilitado), além do slot oculto `#painel-historico`.
- [ ] **UI-LAY-04:** Nenhum recurso externo é requisitado na aba Rede (Network) do navegador.

### `RV-UI-FRM` — Tarefa `UI-FRM` (`frontend/ui.js`)
- [ ] **UI-FRM-01:** `popularSelectModelos` preenche `#campo-modelo` preservando `id` em `value` e `titulo` no texto visível.
- [ ] **UI-FRM-02:** Campo `#campo-prazo` orienta a digitação no formato `dd/mm/aaaa` (placeholder/máscara leve de barras sem impedir correção pelo usuário).
- [ ] **UI-FRM-03:** `exibirErrosValidacao` mostra a frase-resumo em `#alerta-formulario` e a mensagem específica abaixo de cada campo reprovado (`#erro-<campo>`), limpando erros anteriores resolvidos.
- [ ] **UI-FRM-04:** `definirCarregamentoEnvio(true)` desabilita `#btn-gerar` durante requisição em andamento, impedindo envio duplicado.

### `RV-UI-PRV` — Tarefa `UI-PRV` (`frontend/ui.js`)
- [ ] **UI-PRV-01:** `renderizarPrevia(assunto, corpo)` oculta `#previa-vazia`, exibe `#previa-conteudo`, preenche `#previa-assunto` e divide `corpo` em parágrafos visuais.
- [ ] **UI-PRV-02:** Textos contendo `<script>alert(1)</script>` ou `<b>teste</b>` são exibidos literalmente como texto puro (`textContent`), sem execução nem interpretação como HTML.
- [ ] **UI-PRV-03:** `#btn-copiar` fica habilitado quando há prévia e copia `"Assunto: <assunto>\n\n<corpo>"` para a área de transferência, exibindo confirmação visual em `#status-copia`.

### `RV-UI-EXP` — Tarefa `UI-EXP` (`frontend/ui.js`)
- [ ] **UI-EXP-01:** Mantém exatamente um único formato selecionado entre `txt`, `md`, `html` e `pdf` (`txt` selecionado por padrão ao abrir).
- [ ] **UI-EXP-02:** Mantém `#btn-baixar` desabilitado (`disabled`) enquanto não houver rascunho válido gerado, habilitando-o somente quando `definirBotaoBaixarHabilitado(true)` é acionado.

---

## Bloco 3 — Integração entre a Página e a API

### `RV-INT-GER` — Tarefa `INT-GER` (`frontend/integracao.js`)
- [ ] **INT-GER-01:** Ao abrir `http://127.0.0.1:8000/`, carrega automaticamente os 3 modelos via `GET /api/modelos` e popula `#campo-modelo`.
- [ ] **INT-GER-02:** Ao submeter `#form-rascunho` com dados válidos (`200`), renderiza o assunto e o corpo na coluna direita, limpa alertas de erro e habilita `#btn-copiar` e `#btn-baixar`.
- [ ] **INT-GER-03:** Ao submeter com dados inválidos (`422`), exibe o resumo e os erros individuais abaixo dos campos reprovados.
- [ ] **INT-GER-04:** Com o servidor FastAPI parado, exibe mensagem clara de falha de conexão local em `#alerta-formulario` e reabilita `#btn-gerar`.

### `RV-INT-DWN` — Tarefa `INT-DWN` (`frontend/integracao.js`)
- [ ] **INT-DWN-01:** Ao clicar em `#btn-baixar`, envia `POST /api/rascunhos/exportar` com os dados do último rascunho válido e o formato atualmente selecionado (`txt`, `md`, `html` ou `pdf`).
- [ ] **INT-DWN-02:** Dispara o download no navegador utilizando exatamente o nome de arquivo enviado pelo backend no cabeçalho `Content-Disposition`.
- [ ] **INT-DWN-03:** Realiza downloads consecutivos nos 4 formatos **sem recarregar a página**, mantendo intactos os campos preenchidos no formulário e o rascunho na pré-visualização.

### `RV-INT-SES` — Tarefa Opcional `INT-SES` (`frontend/integracao.js`)
- [ ] **INT-SES-01:** Guarda os últimos rascunhos gerados (até 5 itens) exclusivamente em `window.localStorage`, sem requisição nem gravação de histórico no servidor (Requisito A5).
- [ ] **INT-SES-02:** Torna `#painel-historico` visível, lista os rascunhos recentes e permite clicar em um item para restaurar seus campos no formulário e sua pré-visualização na tela.
- [ ] **INT-SES-03:** O botão `#btn-limpar-historico` remove os dados do `localStorage` e esvazia a lista exibida.
