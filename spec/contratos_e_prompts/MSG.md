# Contrato e Prompt Congelado — `MSG`

- **Bloco:** Bloco 1 — Backend: validação
- **Arquivo-alvo:** `backend/validacao.py` (função `montar_mensagem_erro`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_validacao.py -k test_msg`

---

## Prompt Congelado

```text
Edite exclusivamente a função `montar_mensagem_erro` no arquivo `backend/validacao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def montar_mensagem_erro(
    campos_reprovados: dict[str, str],
) -> dict[str, str | dict[str, str]]:

Regras obrigatórias:
1. Ordem fixa oficial dos campos e respectivos nomes de exibição:
   - "modelo": "Modelo de comunicação"
   - "destinatario": "Destinatário"
   - "ativo": "Ativo ou referência"
   - "situacao": "Situação"
   - "acao": "Ação ou solicitação"
   - "prazo": "Prazo de retorno"
   - "formato": "Formato de exportação"
2. Se `campos_reprovados` contiver qualquer chave fora dessa lista oficial, lance `ValueError`.
3. Se `campos_reprovados` estiver vazio (`{}`), retorne `{"resumo": "", "erros_por_campo": {}}`.
4. Ordene os campos presentes estritamente pela ordem fixa oficial acima, independentemente da ordem das chaves no dicionário recebido.
5. Para cada campo reprovado e seu respectivo motivo (`valor.strip()`):
   - Se o motivo for `""` ou `"obrigatorio"` (ignorando caixa), a mensagem individual em `erros_por_campo[campo]` deve ser: `"O campo <Nome> é obrigatório."`
   - Se o motivo for `"invalido"` (ignorando caixa), a mensagem individual deve ser: `"Valor inválido para o campo <Nome>."`
   - Para qualquer outro texto não vazio (ex.: mensagem detalhada vinda da validação de prazo), preserve esse texto normalizado (`valor.strip()`) como mensagem individual do campo.
6. Monte a frase-resumo (`"resumo"`) com os nomes de exibição na ordem fixa:
   - Se houver 1 campo reprovado: `"Preencha corretamente o campo: <Nome>."`
   - Se houver 2 ou mais campos reprovados: `"Preencha corretamente os campos: <Nome 1>, <Nome 2> e <Último Nome>."` (separando os anteriores por `", "` e ligando o último por `" e "`).
7. Retorne `{"resumo": resumo, "erros_por_campo": erros_por_campo}`. Não altere nenhum outro arquivo do repositório.

Exemplos de referência:
- Entrada: `{}`
  Saída: `{"resumo": "", "erros_por_campo": {}}`
- Entrada: `{"acao": "obrigatorio", "destinatario": "obrigatorio"}`
  Saída: `{
    "resumo": "Preencha corretamente os campos: Destinatário e Ação ou solicitação.",
    "erros_por_campo": {
      "destinatario": "O campo Destinatário é obrigatório.",
      "acao": "O campo Ação ou solicitação é obrigatório."
    }
  }`
```
