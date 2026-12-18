# Contrato e Prompt Congelado — `NOM`

- **Bloco:** Bloco 1 — Backend: exportação e API
- **Arquivo-alvo:** `backend/exportacao.py` (função `nomear_arquivo`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_exportacao.py -k test_nom`

---

## Prompt Congelado

```text
Edite exclusivamente a função `nomear_arquivo` no arquivo `backend/exportacao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

from datetime import date

def nomear_arquivo(
    codigo_modelo: str,
    ativo: str,
    data_referencia: date,
    formato: str,
) -> str:

Regras obrigatórias:
1. Aceite apenas os formatos `"txt"`, `"md"`, `"html"` e `"pdf"` (ignorando maiúsculas/minúsculas e espaços nas pontas); para qualquer outro valor, lance `ValueError`.
2. Monte o nome no padrão exato: `"<modelo_seguro>_<ativo_seguro>_<aaaa-mm-dd>.<ext>"`.
3. Para gerar `"<modelo_seguro>"` e `"<ativo_seguro>"`: remova acentos (decomposição Unicode NFD removendo marcas diacríticas), converta para minúsculas, substitua qualquer sequência de caracteres fora de `[a-z0-9]` por um único hífen `"-"`, e remova hífens do início e do fim.
4. Limite `"<ativo_seguro>"` a no máximo 40 caracteres (removendo eventual hífen restante no final após o corte). Se nada sobrar após a limpeza, use `"ativo"`.
5. Se `"<modelo_seguro>"` ficar vazio após a limpeza, lance `ValueError`. Não altere nenhum outro arquivo do repositório.

Exemplos de referência (`data_referencia = date(2026, 12, 10)`):
- `("01_solicitacao_informacoes", "Portal de Saúde / Produção: #1", date(2026, 12, 10), "PDF")`
  -> `"01-solicitacao-informacoes_portal-de-saude-producao-1_2026-12-10.pdf"`
- `("02_acao_preventiva", "Sistema Integrado de Auditoria Nacional Remota", date(2026, 12, 10), "txt")`
  -> `"02-acao-preventiva_sistema-integrado-de-auditoria-nacional_2026-12-10.txt"`
- `("03_solicitacao_retorno", "///:::***", date(2026, 12, 10), "md")`
  -> `"03-solicitacao-retorno_ativo_2026-12-10.md"`
```
