# Contrato e Prompt Congelado — `MAR`

- **Bloco:** Bloco 1 — Backend: composição
- **Arquivo-alvo:** `backend/composicao.py` (função `conferir_marcadores`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_composicao.py -k test_mar`

---

## Prompt Congelado

```text
Edite exclusivamente a função `conferir_marcadores` no arquivo `backend/composicao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def conferir_marcadores(texto_base: str) -> dict[str, list[str]]:

Regras obrigatórias:
1. Os cinco marcadores obrigatórios válidos são: `"destinatario"`, `"ativo"`, `"situacao"`, `"acao"` e `"prazo"`, escritos no texto-base entre chaves simples, sem espaços internos (ex.: `{ativo}`).
2. Analise `texto_base` e retorne um dicionário com exatamente três chaves:
   - `"ausentes"`: lista ordenada alfabeticamente dos marcadores obrigatórios que não aparecem de forma bem formada em `texto_base`.
   - `"desconhecidos"`: lista deduplicada e ordenada alfabeticamente de marcadores bem formados (`{nome}`, onde `nome` possui apenas letras/dígitos/underscore) cujo nome não está entre os cinco obrigatórios (retornar o nome sem as chaves).
   - `"malformados"`: lista deduplicada, preservando a ordem de ocorrência, de trechos com chaves malformadas (ex.: chave aberta sem fechar `"{ativo"`, chave fechada sem abrir `"ativo}"`, chaves vazias `"{}"`, chaves aninhadas ou com espaços internos `"{ ativo }"`).
3. Se o texto-base estiver completamente válido, retorne `{"ausentes": [], "desconhecidos": [], "malformados": []}`.
4. Não altere nenhum outro arquivo do repositório.

Exemplos de referência:
- Entrada: `"ASSUNTO: Teste {ativo}\n\nCORPO:\n{destinatario} {situacao} {acao} {prazo}"`
  Saída: `{"ausentes": [], "desconhecidos": [], "malformados": []}`
- Entrada: `"Olá {destinatario}, setor {setor}, vazio {} e aberto {situacao"`
  Saída: `{"ausentes": ["acao", "ativo", "prazo", "situacao"], "desconhecidos": ["setor"], "malformados": ["{}", "{situacao"]}`
```
