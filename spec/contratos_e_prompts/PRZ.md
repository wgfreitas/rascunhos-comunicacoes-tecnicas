# Contrato e Prompt Congelado — `PRZ`

- **Bloco:** Bloco 1 — Backend: validação
- **Arquivo-alvo:** `backend/validacao.py` (função `validar_e_formatar_prazo`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_validacao.py -k test_prz`

---

## Prompt Congelado

```text
Edite exclusivamente a função `validar_e_formatar_prazo` no arquivo `backend/validacao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

from datetime import date

def validar_e_formatar_prazo(prazo: str | None, data_referencia: date) -> str | None:

Regras obrigatórias:
1. Se `prazo` for `None`, vazio (`""`) ou contiver apenas espaços em branco, retorne `None`.
2. Caso contrário, aceite estritamente o formato `"dd/mm/aaaa"` (exatamente 10 caracteres, apenas dígitos ASCII e duas barras nas posições 2 e 5, sem espaços extras nas pontas).
3. Recuse datas impossíveis no calendário (ex.: 31/02/2026, 29/02/2025, 29/02/2100) e datas estritamente anteriores a `data_referencia`, lançando `ValueError` com mensagem clara em português.
4. Aceite datas iguais ou posteriores a `data_referencia`.
5. Para datas válidas, retorne a data por extenso em português, com o dia sem zero à esquerda, mês por extenso em minúsculas e sem ponto final (ex.: `"5 de janeiro de 2027"`, `"15 de dezembro de 2026"`). Não dependa de `locale` do sistema operacional.
6. Não altere nenhum outro arquivo do repositório.

Exemplos de referência (considerando `data_referencia = date(2026, 12, 10)`):
- Entrada: `prazo = None` -> Saída: `None`
- Entrada: `prazo = "05/01/2027"` -> Saída: `"5 de janeiro de 2027"`
- Entrada: `prazo = "10/12/2026"` -> Saída: `"10 de dezembro de 2026"`
- Entrada: `prazo = "31/02/2026"` -> Saída: lança `ValueError`
- Entrada: `prazo = "09/12/2026"` -> Saída: lança `ValueError`
```
