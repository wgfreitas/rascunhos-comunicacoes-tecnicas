# Contrato e Prompt Congelado — `UI-LAY`

- **Bloco:** Bloco 2 — Interface web
- **Arquivos-alvo:** `frontend/index.html`, `frontend/styles.css`
- **Dependências permitidas:** HTML5 e CSS3 puros, sem recursos externos
- **Verificação:** Roteiro `RV-UI-LAY` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente os arquivos `frontend/index.html` e `frontend/styles.css` para construir o layout completo da tela em duas colunas, seguindo estritamente o protótipo visual e o mapa de IDs de `spec/prototipo_visual_tela.md` e `spec/prototipo_visual_tela.svg`.

Regras obrigatórias:
1. Cabeçalho (`<header class="cabecalho">`) com título e subtítulo da aplicação local.
2. Grade principal (`<main class="painel-duas-colunas">`) em duas colunas lado a lado em telas `>= 900px` e coluna única responsiva em telas menores.
3. Coluna esquerda (`#coluna-formulario`):
   - `<form id="form-rascunho" novalidate>` e alerta de resumo `<div id="alerta-formulario" role="alert" hidden></div>`.
   - Os seis campos na ordem fixa, com `<label for="...">` associados e `<span class="erro-campo" id="erro-<nome>"></span>` logo abaixo de cada campo:
     1) `<select id="campo-modelo" name="modelo">`
     2) `<input type="text" id="campo-destinatario" name="destinatario">`
     3) `<input type="text" id="campo-ativo" name="ativo">`
     4) `<textarea id="campo-situacao" name="situacao"></textarea>`
     5) `<textarea id="campo-acao" name="acao"></textarea>`
     6) `<input type="text" id="campo-prazo" name="prazo" placeholder="dd/mm/aaaa" maxlength="10" inputmode="numeric">`
   - Botão `<button type="submit" id="btn-gerar">Gerar rascunho</button>`.
4. Coluna direita (`#coluna-resultado`):
   - Card `#painel-previa` contendo `#previa-vazia`, `#previa-conteudo` (inicialmente `hidden`, com `#previa-assunto` e `#previa-corpo`), botão `<button type="button" id="btn-copiar" disabled>Copiar texto</button>` e `<span id="status-copia" aria-live="polite"></span>`.
   - Card `#painel-exportacao` contendo os 4 seletores `input[type="radio"][name="formato"]` (`#formato-txt` com `value="txt"` marcado por padrão, `#formato-md` com `value="md"`, `#formato-html` com `value="html"`, `#formato-pdf` com `value="pdf"`), botão `<button type="button" id="btn-baixar" disabled>Baixar arquivo</button>` e `<div id="alerta-exportacao" role="alert" hidden></div>`.
   - Contêiner reservado `<section id="painel-historico" hidden>` contendo `<ul id="lista-historico"></ul>` e `<button type="button" id="btn-limpar-historico">Limpar histórico</button>`.
5. Mantenha `<script type="module" src="/integracao.js"></script>` ao final do `<body>`. Não utilize recursos externos nem edite outros arquivos.
```
