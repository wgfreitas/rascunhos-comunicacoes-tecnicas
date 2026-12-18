# Contrato e Prompt Congelado — `INT-SES` *(Opcional)*

- **Bloco:** Bloco 3 — Integração entre a página e a API *(executada somente se aprovada na decisão pós-piloto)*
- **Arquivo-alvo:** `frontend/integracao.js`
- **Dependências permitidas:** JavaScript puro (`window.localStorage`), sem armazenamento no servidor
- **Verificação:** Roteiro `RV-INT-SES` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `frontend/integracao.js` (preservando integralmente `INT-GER` e `INT-DWN`) para implementar o histórico leve de rascunhos recentes apenas no navegador (`window.localStorage`), sem qualquer gravação no servidor (Requisito A5).

Regras obrigatórias:
1. Utilize a chave fixa `"rascunhos_comunicacoes_historico_v1"` no `localStorage`, guardando no máximo os 5 rascunhos válidos mais recentes (cada item contendo `{ dadosFormulario, assunto, corpo, criadoEm }`).
2. Torne visível o contêiner `<section id="painel-historico">` na inicialização e atualize `<ul id="lista-historico">` sempre que um novo rascunho for gerado com sucesso (`200`), exibindo itens clicáveis (usando `textContent`) com o assunto/ativo.
3. Ao clicar em um item de `#lista-historico`, restaure os campos no formulário (`preencherFormulario(item.dadosFormulario)`), restaure `ultimoPayloadValido = { ...item.dadosFormulario }`, exiba a pré-visualização (`renderizarPrevia(item.assunto, item.corpo)`), limpe eventuais erros e habilite `#btn-baixar`.
4. Ao clicar em `#btn-limpar-historico`, remova a chave do `localStorage` e atualize `#lista-historico`.
5. Trate exceções de leitura/JSON corrompido no `localStorage` sem quebrar a página. Não envie histórico ao backend e não edite outros arquivos.
```
