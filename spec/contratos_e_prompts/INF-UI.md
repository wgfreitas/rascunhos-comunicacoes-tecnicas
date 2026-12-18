# Contrato e Prompt Congelado — `INF-UI`

- **Bloco:** Bloco 0 — Infraestrutura *(executado na preparação ou na rodada-base conforme decisão pós-piloto)*
- **Arquivos-alvo:** `frontend/index.html`, `frontend/styles.css`, `frontend/api.js`
- **Dependências permitidas:** HTML5, CSS3 e JavaScript puro (ES Modules), sem bibliotecas externas
- **Verificação:** Roteiro `RV-INF-UI` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Implemente a casca inicial da página web local editando exclusivamente os arquivos `frontend/index.html`, `frontend/styles.css` e `frontend/api.js`, usando apenas HTML5, CSS3 e JavaScript puro (ES Modules), sem bibliotecas ou URLs externas.

Regras obrigatórias:
1. Em `frontend/index.html`:
   - Configure documento HTML5 em português (`lang="pt-BR"`, `<meta charset="utf-8">`, `viewport`), título "Padronização de Comunicações Técnicas — Operações de TI", vínculo local `<link rel="stylesheet" href="/styles.css">`, contêiner principal `<div id="app">` com `<header class="cabecalho">` e `<main class="painel-duas-colunas">`, e script `<script type="module" src="/integracao.js"></script>`.
2. Em `frontend/styles.css`:
   - Defina as variáveis CSS `:root` do protótipo visual (`--cor-fundo: #f4f6f9`, `--cor-superficie: #ffffff`, `--cor-cabecalho: #0f172a`, `--cor-texto: #1e293b`, `--cor-texto-suave: #64748b`, `--cor-borda: #cbd5e1`, `--cor-primaria: #1d4ed8`, `--cor-exportar: #0f766e`, `--cor-erro: #b91c1c`) e estilos-base tipográficos locais (`system-ui`), cartões, botões, campos e mensagens `.erro-campo`.
3. Em `frontend/api.js`, implemente e exporte as três funções assíncronas usando `fetch` na mesma origem local:
   - `listarModelos()`: faz `GET /api/modelos` e retorna a lista `dados.modelos` (`Array<{id, titulo}>`).
   - `gerarRascunho(dados)`: faz `POST /api/rascunhos/gerar` com JSON; se status 200, retorna `{ ok: true, status: 200, dados: await resp.json() }`; se status 422, retorna `{ ok: false, status: 422, erro: await resp.json() }`.
   - `exportarRascunho(dadosComFormato)`: faz `POST /api/rascunhos/exportar` com JSON; se status 200, extrai o nome do arquivo do cabeçalho `Content-Disposition` (`filename="..."`, com fallback `"rascunho_exportado"`) e retorna `{ ok: true, status: 200, blob: await resp.blob(), nomeArquivo }`; se status 422, retorna `{ ok: false, status: 422, erro: await resp.json() }`.
   - Em caso de falha de conexão com o servidor (`TypeError` do `fetch`), lance um `Error("Não foi possível conectar ao servidor local.")` com propriedade `erro.tipo = "conexao"`.
4. Não edite `frontend/ui.js`, `frontend/integracao.js` nem arquivos em `backend/`.
```
