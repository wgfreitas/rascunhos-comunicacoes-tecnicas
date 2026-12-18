# Contrato e Prompt Congelado — `HTM`

- **Bloco:** Bloco 1 — Backend: exportação e API
- **Arquivo-alvo:** `backend/exportacao.py` (função `preparar_html`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_exportacao.py -k test_htm`

---

## Prompt Congelado

```text
Edite exclusivamente a função `preparar_html` no arquivo `backend/exportacao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def preparar_html(assunto: str, corpo: str) -> bytes:

Regras obrigatórias:
1. Gere um documento HTML5 completo e válido contendo `<!DOCTYPE html>`, `<html lang="pt-BR">`, `<head>` com `<meta charset="utf-8">` e `<title>`, e `<body>` com `<h1>` contendo o assunto e cada parágrafo do corpo (separado por linha em branco `"\n\n"`) dentro de `<p>...</p>`.
2. Converta em entidades HTML todos os caracteres especiais (`&`, `<`, `>`, `"`, `'`) presentes no assunto e no corpo.
3. Não inclua nenhum recurso externo (proibido incluir URLs `http://` ou `https://`, `<link>`, `src=` ou scripts).
4. Preserve todos os acentos e símbolos UTF-8 e retorne o resultado codificado em `bytes` UTF-8. Não altere nenhum outro arquivo do repositório.

Exemplo de referência:
- `assunto = "Sistema A & B <Homologação>"`
- `corpo = 'Verificar "tag" <script>.\n\nSegundo parágrafo.'`
- Saída: documento HTML5 em bytes UTF-8 com `<title>Sistema A &amp; B &lt;Homologação&gt;</title>`, `<h1>Sistema A &amp; B &lt;Homologação&gt;</h1>` e dois elementos `<p>` com entidades escapadas.
```
