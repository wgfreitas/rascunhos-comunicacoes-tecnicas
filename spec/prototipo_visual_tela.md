# Protótipo Visual e Contrato de DOM da Interface Web (Base Congelada)

- **Arquivo vetorial de referência:** `spec/prototipo_visual_tela.svg`
- **Status:** Congelado antes da primeira sessão (`v0.0-stage2-congelado`)
- **Finalidade:** Garantir compatibilidade visual e estrutural entre sessões independentes das tarefas `INF-UI` (Bloco 0), `UI-LAY`, `UI-FRM`, `UI-PRV`, `UI-EXP` (Bloco 2), `INT-GER`, `INT-DWN`, `INT-SES` (Bloco 3) e `TST-E2E` (Bloco 4).

---

## 1. Diretrizes Visuais e Tokens CSS (`frontend/styles.css`)

- **Proibição de recursos externos (Critério S2 / Requisito A5):** nenhuma fonte do Google Fonts, ícone remoto, CDN ou framework externo pode ser carregado. Usar pilha tipográfica local (`system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`).
- **Paleta de cores de referência (variáveis CSS `:root`):**
  - `--cor-fundo`: `#f4f6f9`
  - `--cor-superficie`: `#ffffff`
  - `--cor-cabecalho`: `#0f172a`
  - `--cor-texto`: `#1e293b`
  - `--cor-texto-suave`: `#64748b`
  - `--cor-borda`: `#cbd5e1`
  - `--cor-primaria`: `#1d4ed8` (hover `#1e40af`)
  - `--cor-exportar`: `#0f766e` (hover `#115e59`)
  - `--cor-erro`: `#b91c1c` (fundo de alerta `#fef2f2`, borda `#fecaca`)
- **Layout principal (`.painel-duas-colunas`):**
  - Em telas `>= 900px`: grade CSS de **duas colunas iguais** (`grid-template-columns: 1fr 1fr; gap: 24px; max-width: 1200px; margin: 24px auto`).
  - Em telas `< 900px`: empilhamento responsivo em coluna única (`1fr`).

---

## 2. Mapa Congelado de Identificadores do DOM (`frontend/index.html`)

Todas as tarefas dos Blocos 2, 3 e 4 devem utilizar **exatamente** os identificadores abaixo:

### Cabeçalho e Estrutura
- `<header class="cabecalho">`: título da aplicação e subtítulo descritivo.
- `<main class="painel-duas-colunas">`: contêiner das duas colunas.

### Coluna Esquerda (`#coluna-formulario`)
- `<form id="form-rascunho" novalidate>`: formulário principal.
- `<div id="alerta-formulario" role="alert" hidden>`: área para frase-resumo de validação (422) ou erro de conexão com o servidor local.
- **Os 6 campos do formulário e seus respectivos elementos de erro individual (`<span class="erro-campo" ...>`):**
  1. `<select id="campo-modelo" name="modelo">` + `<span class="erro-campo" id="erro-modelo"></span>`
  2. `<input type="text" id="campo-destinatario" name="destinatario">` + `<span class="erro-campo" id="erro-destinatario"></span>`
  3. `<input type="text" id="campo-ativo" name="ativo">` + `<span class="erro-campo" id="erro-ativo"></span>`
  4. `<textarea id="campo-situacao" name="situacao"></textarea>` + `<span class="erro-campo" id="erro-situacao"></span>`
  5. `<textarea id="campo-acao" name="acao"></textarea>` + `<span class="erro-campo" id="erro-acao"></span>`
  6. `<input type="text" id="campo-prazo" name="prazo" placeholder="dd/mm/aaaa" maxlength="10" inputmode="numeric">` + `<span class="erro-campo" id="erro-prazo"></span>`
- `<button type="submit" id="btn-gerar">Gerar rascunho</button>`

### Coluna Direita (`#coluna-resultado`)
- **Card de Pré-visualização (`#painel-previa`):**
  - `<p id="previa-vazia">`: mensagem exibida enquanto nenhum rascunho válido foi gerado.
  - `<div id="previa-conteudo" hidden>`: contêiner exibido após geração bem-sucedida:
    - `<div id="previa-assunto"></div>`: texto do assunto gerado.
    - `<div id="previa-corpo"></div>`: parágrafos `<p>` do corpo renderizados exclusivamente com `textContent` (jamais `innerHTML`).
  - `<button type="button" id="btn-copiar" disabled>Copiar texto</button>` + `<span id="status-copia" aria-live="polite"></span>`.
- **Card de Exportação (`#painel-exportacao`):**
  - Quatro seletores do tipo rádio (`input[type="radio"][name="formato"]`) com valores exatos `"txt"` (marcado por padrão), `"md"`, `"html"` e `"pdf"` e IDs `#formato-txt`, `#formato-md`, `#formato-html`, `#formato-pdf`.
  - `<button type="button" id="btn-baixar" disabled>Baixar arquivo</button>` (permanece `disabled` enquanto não houver rascunho válido exibido).
  - `<div id="alerta-exportacao" role="alert" hidden></div>`: área para feedback ou erro de exportação.
- **Card Reservado para Histórico Local Opcional (`#painel-historico`):**
  - `<section id="painel-historico" hidden>` contendo `<ul id="lista-historico"></ul>` e `<button type="button" id="btn-limpar-historico">Limpar histórico</button>` (permanece oculto salvo se a tarefa opcional `INT-SES` for executada).

---

## 3. Contratos dos Módulos JavaScript (`frontend/`)

1. **`frontend/api.js` (`INF-UI`):**
   - `listarModelos()` → `GET /api/modelos` → retorna `Array<{id, titulo}>`.
   - `gerarRascunho(dados)` → `POST /api/rascunhos/gerar` → retorna `{ ok: true, status: 200, dados }` ou `{ ok: false, status: 422, erro }` (ou lança erro de conexão com `tipo: "conexao"`).
   - `exportarRascunho(dadosComFormato)` → `POST /api/rascunhos/exportar` → retorna `{ ok: true, status: 200, blob, nomeArquivo }` (extraindo `filename` do cabeçalho `Content-Disposition`) ou `{ ok: false, status: 422, erro }`.
2. **`frontend/ui.js` (Bloco 2: `UI-FRM`, `UI-PRV`, `UI-EXP`):**
   - `UI-FRM`: `popularSelectModelos(modelos)`, `configurarCampoPrazo()`, `lerDadosFormulario()`, `preencherFormulario(dados)`, `exibirErrosValidacao(resumo, errosPorCampo)`, `limparErrosValidacao()`, `definirCarregamentoEnvio(ativo)`.
   - `UI-PRV`: `renderizarPrevia(assunto, corpo)`, `limparPrevia()`, `copiarTextoPrevia()`.
   - `UI-EXP`: `obterFormatoSelecionado()`, `definirFormatoSelecionado(formato)`, `definirBotaoBaixarHabilitado(habilitado)`, `exibirErroExportacao(mensagem)`.
3. **`frontend/integracao.js` (Bloco 3: `INT-GER`, `INT-DWN`, `INT-SES`):**
   - Importa `api.js` e `ui.js`, gerencia o estado do último rascunho válido em memória (`ultimoPayloadValido`) sem recarregar a página e, se `INT-SES` for adotada, sincroniza os últimos rascunhos em `localStorage`.
