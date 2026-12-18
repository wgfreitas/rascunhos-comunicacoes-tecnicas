# Contrato e Prompt Congelado — `PON`

- **Bloco:** Bloco 1 — Backend: composição
- **Arquivo-alvo:** `backend/composicao.py` (função `fechar_frase`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_composicao.py -k test_pon`

---

## Prompt Congelado

```text
Edite exclusivamente a função `fechar_frase` no arquivo `backend/composicao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def fechar_frase(texto: str) -> str:

Regras obrigatórias:
1. Remova espaços em branco à direita do texto. Se o resultado for vazio (`""`), retorne `""`.
2. Se o texto já terminar com exatamente um sinal de pontuação final (`"."`, `"!"` ou `"?"`), precedido por um caractere que não seja sinal de pontuação nem espaço antes de pontuação repetida, mantenha o texto inalterado.
3. Se o texto terminar com múltiplos sinais de pontuação (ex.: `".."`, `"..."`, `"!!"`, `"?!"`, `".;"`, `"! ?"`, `". . ."`) ou com pontuação não terminal (`","`, `";"`, `":"`), substitua todo o bloco final de sinais de pontuação (e espaços intercalados no final) por um único ponto final `"."`.
4. Se o texto não terminar com pontuação (ex.: terminar com letra, dígito, `")"` ou `'"'`), adicione um único ponto final `"."` ao fim.
5. Nunca altere letras maiúsculas ou minúsculas nem o conteúdo anterior do texto. Não altere nenhum outro arquivo do repositório.

Exemplos de referência:
- `"Disco em 90% de uso"` -> `"Disco em 90% de uso."`
- `"O serviço já voltou?"` -> `"O serviço já voltou?"`
- `"Falha crítica no nó 2...  "` -> `"Falha crítica no nó 2."`
- `"Aguardando retorno;"` -> `"Aguardando retorno."`
```
