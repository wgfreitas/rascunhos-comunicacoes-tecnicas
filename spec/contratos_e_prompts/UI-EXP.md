# Contrato e Prompt Congelado — `UI-EXP`

- **Bloco:** Bloco 2 — Interface web
- **Arquivo-alvo:** `frontend/ui.js`
- **Dependências permitidas:** JavaScript puro (ES Modules), sem recursos externos
- **Verificação:** Roteiro `RV-UI-EXP` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `frontend/ui.js` (preservando integralmente as funções existentes no módulo) para implementar e exportar o controle da escolha de formato e do botão de download:

Funções obrigatórias a implementar e exportar:
1. `obterFormatoSelecionado()`:
   - Lê o `input[type="radio"][name="formato"]:checked` (garantindo que apenas um único formato entre `"txt"`, `"md"`, `"html"` e `"pdf"` esteja selecionado; caso nenhum esteja marcado, marca `#formato-txt` e retorna `"txt"`).
2. `definirFormatoSelecionado(formato)`:
   - Marca apenas o seletor rádio correspondente a `formato` (`"txt"`, `"md"`, `"html"` ou `"pdf"`), desmarcando os demais.
3. `definirBotaoBaixarHabilitado(habilitado)`:
   - Define `disabled = !habilitado` em `#btn-baixar`, mantendo o botão desabilitado enquanto não houver rascunho válido.
4. `exibirErroExportacao(mensagem)`:
   - Se `mensagem` for vazia/nula, oculta e limpa `#alerta-exportacao`; caso contrário, exibe `mensagem` via `textContent` em `#alerta-exportacao` (`hidden = false`).

Não faça chamadas de rede em `frontend/ui.js` e não edite outros arquivos.
```
