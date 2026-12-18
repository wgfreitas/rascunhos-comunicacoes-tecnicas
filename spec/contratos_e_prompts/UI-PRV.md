# Contrato e Prompt Congelado — `UI-PRV`

- **Bloco:** Bloco 2 — Interface web
- **Arquivo-alvo:** `frontend/ui.js`
- **Dependências permitidas:** JavaScript puro (ES Modules), sem recursos externos
- **Verificação:** Roteiro `RV-UI-PRV` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `frontend/ui.js` (preservando integralmente as funções existentes no módulo) para implementar e exportar as funções da pré-visualização na coluna direita:

Funções obrigatórias a implementar e exportar:
1. `renderizarPrevia(assunto, corpo)`:
   - Oculta `#previa-vazia` (`hidden = true`) e exibe `#previa-conteudo` (`hidden = false`).
   - Define o texto de `#previa-assunto` estritamente via `textContent`.
   - Esvazia `#previa-corpo` e, para cada parágrafo de `corpo` separado por `"\n\n"`, cria um elemento `<p>` definindo seu conteúdo estritamente via `textContent` (NUNCA interprete o texto como HTML nem use `innerHTML` com dados do rascunho).
   - Habilita `#btn-copiar` (`disabled = false`) e limpa `#status-copia`.
2. `limparPrevia()`:
   - Oculta `#previa-conteudo`, exibe `#previa-vazia`, esvazia `#previa-assunto` e `#previa-corpo`, desabilita `#btn-copiar` e limpa `#status-copia`.
3. `copiarTextoPrevia()`:
   - Monta o texto completo `"Assunto: <assunto>\n\n<corpo>"` a partir do rascunho atualmente exibido, copia para a área de transferência (`navigator.clipboard.writeText`, com fallback seguro por `<textarea>` temporário se necessário) e exibe `"Copiado!"` em `#status-copia`.

Não faça chamadas de rede em `frontend/ui.js` e não edite outros arquivos.
```
