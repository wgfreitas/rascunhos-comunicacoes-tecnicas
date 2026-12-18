# Contrato e Prompt Congelado — `INT-DWN`

- **Bloco:** Bloco 3 — Integração entre a página e a API
- **Arquivo-alvo:** `frontend/integracao.js`
- **Dependências permitidas:** JavaScript puro (ES Modules) importando `./api.js` e `./ui.js`
- **Verificação:** Roteiro `RV-INT-DWN` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `frontend/integracao.js` (preservando todo o fluxo já implementado em `INT-GER`) para ligar o botão `#btn-baixar` à rota de exportação sem perder o estado da tela.

Regras obrigatórias:
1. Ao clicar em `#btn-baixar`:
   - Se não houver `ultimoPayloadValido` em memória, mantenha `#btn-baixar` desabilitado e não envie requisição.
   - Limpe `#alerta-exportacao` (`exibirErroExportacao("")`), desabilite temporariamente `#btn-baixar` durante o download e obtenha o formato escolhido com `obterFormatoSelecionado()`.
   - Chame `exportarRascunho({ ...ultimoPayloadValido, formato })` (`POST /api/rascunhos/exportar`).
   - Se `ok === true` (`status === 200`): crie uma URL temporária (`URL.createObjectURL(resposta.blob)`), dispare o download por meio de um elemento `<a download>` invisível usando exatamente `resposta.nomeArquivo` (extraído do cabeçalho `Content-Disposition`) e revogue a URL temporária (`URL.revokeObjectURL`) logo após o disparo, **sem recarregar a página e mantendo intactos todos os campos do formulário e a pré-visualização**.
   - Se `status === 422` ou falha de conexão: exiba a mensagem de erro em `#alerta-exportacao` com `exibirErroExportacao(...)`.
   - No `finally`, reabilite `#btn-baixar` caso `ultimoPayloadValido` continue presente.
2. Não edite outros arquivos do repositório.
```
