# Contrato e Prompt Congelado — `UI-FRM`

- **Bloco:** Bloco 2 — Interface web
- **Arquivo-alvo:** `frontend/ui.js`
- **Dependências permitidas:** JavaScript puro (ES Modules), sem recursos externos
- **Verificação:** Roteiro `RV-UI-FRM` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `frontend/ui.js` (preservando quaisquer funções já existentes no módulo) para implementar e exportar as funções de comportamento do formulário previstas no contrato de `spec/prototipo_visual_tela.md`:

Funções obrigatórias a implementar e exportar:
1. `popularSelectModelos(modelos)`:
   - Limpa `#campo-modelo`, insere uma opção inicial `"Selecione um modelo..."` (`value=""`) e adiciona um `<option>` para cada item `{ id, titulo }` usando `textContent` (selecionando o primeiro modelo válido por padrão quando existir).
2. `configurarCampoPrazo()`:
   - Orienta a digitação de `#campo-prazo` no formato `dd/mm/aaaa` (inserindo barras automaticamente ao digitar dígitos e limitando a 10 caracteres, sem impedir apagar com Backspace).
3. `lerDadosFormulario()`:
   - Retorna objeto `{ modelo, destinatario, ativo, situacao, acao, prazo }` lendo os valores atuais dos 6 campos do formulário (`prazo` como `null` se estiver vazio).
4. `preencherFormulario(dados)`:
   - Preenche os 6 campos do formulário com os valores de `dados` (usado para restauração de estado).
5. `limparErrosValidacao()`:
   - Oculta e esvazia `#alerta-formulario`, limpa todos os spans `#erro-modelo`, `#erro-destinatario`, `#erro-ativo`, `#erro-situacao`, `#erro-acao`, `#erro-prazo` e remove `aria-invalid="true"` dos campos.
6. `exibirErrosValidacao(resumo, errosPorCampo = {})`:
   - Chama `limparErrosValidacao()`, exibe `resumo` em `#alerta-formulario` (`hidden = false`) e, para cada chave presente em `errosPorCampo`, escreve a mensagem no respectivo `#erro-<campo>` com `textContent` e marca `aria-invalid="true"` no campo correspondente.
7. `definirCarregamentoEnvio(ativo)`:
   - Quando `ativo === true`, desabilita `#btn-gerar` (`disabled = true`) para impedir envio duplicado e altera seu rótulo para `"Gerando..."`; quando `false`, restaura `"Gerar rascunho"` e `disabled = false`.

Não faça chamadas de rede (`fetch`) em `frontend/ui.js` e não altere outros arquivos.
```
