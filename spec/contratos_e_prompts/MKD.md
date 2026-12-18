# Contrato e Prompt Congelado — `MKD`

- **Bloco:** Bloco 1 — Backend: exportação e API
- **Arquivo-alvo:** `backend/exportacao.py` (função `preparar_markdown`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_exportacao.py -k test_mkd`

---

## Prompt Congelado

```text
Edite exclusivamente a função `preparar_markdown` no arquivo `backend/exportacao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def preparar_markdown(assunto: str, corpo: str) -> bytes:

Regras obrigatórias:
1. Neutralize com barra invertida (`"\\"`) os caracteres que o Markdown interpreta como formatação tanto no assunto quanto no corpo: `\`, `*`, `_`, `#`, `` ` ``, `[`, `]`, `(`, `)`, `>`, `~` e `|`.
2. Neutralize também `"-"` e `"+"` apenas quando aparecerem no início de uma linha (após eventuais espaços iniciais), para evitar interpretação como lista, preservando hífens no meio de palavras/identificadores (ex.: `"Beta-APP-07"`).
3. Formate o assunto como título de nível 1 (`"# <assunto_escapado>"`), seguido de linha em branco (`"\n\n"`) e do corpo em parágrafos separados por `"\n\n"`, terminando com `"\n"`.
4. Preserve todos os acentos e símbolos literais e retorne o resultado em `bytes` UTF-8. Não altere nenhum outro arquivo do repositório.

Exemplo de referência:
- `assunto = "Alerta *Crítico* [Beta-APP-07]"`
- `corpo = "- Item com arquivo_log.txt\n\nVerifique > `/var/log`."`
- Saída (decodificada em UTF-8):
  `"# Alerta \\*Crítico\\* \\[Beta-APP-07\\]\n\n\\- Item com arquivo\\_log.txt\n\nVerifique \\> \\`/var/log\\`.\n"`
```
