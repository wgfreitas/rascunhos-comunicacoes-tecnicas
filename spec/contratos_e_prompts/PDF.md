# Contrato e Prompt Congelado — `PDF`

- **Bloco:** Bloco 1 — Backend: exportação e API
- **Arquivo-alvo:** `backend/exportacao.py` (função `preparar_pdf`)
- **Dependências permitidas:** Biblioteca-padrão do Python 3.11.9 + `fpdf2` (`2.9.0`)
- **Verificação:** `pytest tests/test_exportacao.py -k test_pdf`

---

## Prompt Congelado

```text
Edite exclusivamente a função `preparar_pdf` no arquivo `backend/exportacao.py`, em Python 3.11.9, usando apenas a biblioteca-padrão do Python e a biblioteca `fpdf2` (mantenha intactas as demais funções do arquivo):

from pathlib import Path

def preparar_pdf(
    assunto: str,
    corpo: str,
    caminho_fonte_regular: Path,
    caminho_fonte_negrito: Path,
) -> bytes:

Regras obrigatórias:
1. Gere um documento PDF em formato A4 usando exclusivamente os arquivos TrueType locais informados em `caminho_fonte_regular` e `caminho_fonte_negrito` (não acesse fontes do sistema operacional).
2. Exiba o assunto em destaque (fonte negrito) no topo, seguido do corpo em fonte regular, preservando os parágrafos separados por `"\n\n"`.
3. Garanta quebra automática de linhas dentro das margens e quebra automática de páginas para textos longos que ultrapassem uma página.
4. Preserve integralmente acentos em português e símbolos UTF-8 (como `—`, `º`, `§`, `€`).
5. Gere o PDF integralmente em memória (sem gravar arquivos temporários em disco) e retorne o conteúdo diretamente como `bytes` iniciados por `b"%PDF-"`. Não altere nenhum outro arquivo do repositório.
```
