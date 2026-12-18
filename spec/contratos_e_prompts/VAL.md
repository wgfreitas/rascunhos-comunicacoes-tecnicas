# Contrato e Prompt Congelado — `VAL`

- **Bloco:** Bloco 1 — Backend: validação
- **Arquivo-alvo:** `backend/validacao.py` (função `validar_campos`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_validacao.py -k test_val`

---

## Prompt Congelado

```text
Edite exclusivamente a função `validar_campos` no arquivo `backend/validacao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def validar_campos(dados: dict[str, str | None]) -> dict[str, str]:

Regras obrigatórias:
1. Os cinco campos obrigatórios do formulário, na ordem fixa exata, são:
   "modelo", "destinatario", "ativo", "situacao" e "acao".
2. Rejeite qualquer campo obrigatório ausente do dicionário, com valor None, que não seja string, vazio ("") ou contendo apenas espaços em branco.
3. O campo "prazo" é opcional: se estiver ausente, for None, vazio ou contiver apenas espaços em branco, deve ser aceito e nunca incluído no dicionário de reprovados.
4. Retorne um dicionário mapeando cada campo obrigatório reprovado para a string literal `"obrigatorio"`, preservando estritamente a ordem fixa do formulário nas chaves do dicionário. Se todos os campos obrigatórios forem válidos, retorne `{}`.
5. Não altere nenhum outro arquivo do repositório.

Exemplos de referência:
- Entrada: {"modelo": "01_solicitacao_informacoes", "destinatario": "Ana", "ativo": "SRV-01", "situacao": "Disco cheio", "acao": "Limpar logs", "prazo": None}
  Saída: {}
- Entrada: {"acao": "   ", "destinatario": "", "modelo": "01_solicitacao_informacoes", "ativo": "SRV-01", "situacao": "Disco cheio", "prazo": "   "}
  Saída: {"destinatario": "obrigatorio", "acao": "obrigatorio"}
```
