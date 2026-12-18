# Contrato e Prompt Congelado — `NOR`

- **Bloco:** Bloco 1 — Backend: validação
- **Arquivo-alvo:** `backend/validacao.py` (função `normalizar_campo`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_validacao.py -k test_nor`

---

## Prompt Congelado

```text
Edite exclusivamente a função `normalizar_campo` no arquivo `backend/validacao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def normalizar_campo(texto: str) -> str:

Regras obrigatórias:
1. Normalize o texto para a forma Unicode NFC.
2. Substitua espaço inseparável (\u00a0), tabulações (\t) e quebras de linha (\r, \n) por um espaço comum (" ").
3. Remova caracteres invisíveis de largura zero e hífens suaves: \u200b, \u200c, \u200d, \ufeff, \u2060 e \u00ad.
4. Reduza qualquer sequência de múltiplos espaços internos para um único espaço e remova espaços do início e do fim.
5. Não altere letras maiúsculas, minúsculas, acentos nem símbolos.
6. Não altere nenhum outro arquivo do repositório.

Exemplos de referência:
- Entrada: "  Servidor\u00a0de\u200b  Dados\t— 1º Nível  \n"
  Saída: "Servidor de Dados — 1º Nível"
- Entrada: "Aten\u0063\u0327a\u0303o:  Custo € 50"
  Saída: "Atenção: Custo € 50"
```
