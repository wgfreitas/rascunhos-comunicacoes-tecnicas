# Contrato e Prompt Congelado — `EXP`

- **Bloco:** Bloco 1 — Backend: exportação e API
- **Arquivo-alvo:** `backend/exportacao.py` (função `preparar_txt`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_exportacao.py -k test_exp`

---

## Prompt Congelado

```text
Edite exclusivamente a função `preparar_txt` no arquivo `backend/exportacao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def preparar_txt(assunto: str, corpo: str) -> bytes:

Regras obrigatórias:
1. Monte o texto no formato exato: `"Assunto: <assunto>\n\n<corpo>\n"`.
2. Normalize quebras de linha do corpo para `"\n"` e remova espaços/quebras extras nas pontas de `assunto` e `corpo` antes da montagem.
3. Preserve todos os acentos, símbolos e parágrafos.
4. Retorne o resultado codificado em `bytes` UTF-8. Não altere nenhum outro arquivo do repositório.

Exemplo de referência:
- `assunto = "Aviso — SRV-01"`, `corpo = "Olá Ana,\n\nParágrafo 1 com ação.\n\nParágrafo 2."`
- Saída (decodificada em UTF-8): `"Assunto: Aviso — SRV-01\n\nOlá Ana,\n\nParágrafo 1 com ação.\n\nParágrafo 2.\n"`
```
