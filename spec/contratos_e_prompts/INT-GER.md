# Contrato e Prompt Congelado — `INT-GER`

- **Bloco:** Bloco 3 — Integração entre a página e a API
- **Arquivo-alvo:** `frontend/integracao.js`
- **Dependências permitidas:** JavaScript puro (ES Modules) importando `./api.js` e `./ui.js`
- **Verificação:** Roteiro `RV-INT-GER` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `frontend/integracao.js` para integrar o carregamento de modelos e a geração de rascunhos entre a página e a API local, importando as funções de `./api.js` e `./ui.js`.

Regras obrigatórias:
1. Mantenha em memória no módulo o estado do último pedido válido aceito pela API (`let ultimoPayloadValido = null`, com getter/setter interno reutilizável pelas demais tarefas de integração).
2. Ao carregar o DOM (`DOMContentLoaded`):
   - Inicialize `configurarCampoPrazo()`, `limparPrevia()`, `definirBotaoBaixarHabilitado(false)` e vincule o clique de `#btn-copiar` a `copiarTextoPrevia()`.
   - Chame `listarModelos()` (`GET /api/modelos`) e popule `#campo-modelo` com `popularSelectModelos(modelos)`. Em caso de falha de conexão com o servidor local, exiba mensagem clara em português em `#alerta-formulario`.
3. No evento `submit` de `#form-rascunho` (`event.preventDefault()`):
   - Impeça envio duplicado ativando `definirCarregamentoEnvio(true)`, limpe erros anteriores (`limparErrosValidacao()` e `exibirErroExportacao("")`) e leia os 6 campos com `lerDadosFormulario()`.
   - Chame `gerarRascunho(dados)` (`POST /api/rascunhos/gerar`):
     - Se `status === 200` (`ok === true`): salve `ultimoPayloadValido = { ...dados }`, chame `renderizarPrevia(resposta.dados.assunto, resposta.dados.corpo)` e habilite o botão de download (`definirBotaoBaixarHabilitado(true)`).
     - Se `status === 422`: chame `exibirErrosValidacao(resposta.erro.resumo, resposta.erro.erros_por_campo)`.
   - Se ocorrer falha de conexão com o servidor local, exiba mensagem clara em `#alerta-formulario` sem quebrar a página.
   - No `finally`, restaure `definirCarregamentoEnvio(false)`.
4. Não recarregue a página nem edite outros arquivos.
```
