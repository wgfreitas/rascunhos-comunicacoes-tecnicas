# Contrato e Prompt Congelado — `GER`

- **Bloco:** Bloco 1 — Backend: composição
- **Arquivo-alvo:** `backend/composicao.py` (função `compor_comunicacao`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_composicao.py -k test_ger`

---

## Prompt Congelado

```text
Edite exclusivamente a função `compor_comunicacao` no arquivo `backend/composicao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

def compor_comunicacao(
    texto_base: str,
    destinatario: str,
    ativo: str,
    situacao: str,
    acao: str,
    prazo: str | None = None,
) -> tuple[str, str]:

Regras obrigatórias:
1. O `texto_base` segue o formato: linha 1 iniciada por `"ASSUNTO: "`, seguida por uma linha em branco, uma linha contendo `"CORPO:"` e o texto do corpo a partir da linha seguinte. Extraia assunto e corpo removendo os rótulos `"ASSUNTO:"` e `"CORPO:"` e preservando quebras de linha com `"\n"`.
2. Quando `prazo` for `None` ou vazio/só com espaços, remova integralmente qualquer linha que contenha `"{prazo}"` e elimine a linha em branco extra resultante (evitando três quebras de linha seguidas `"\n\n\n"`).
3. Substitua os marcadores `{destinatario}`, `{ativo}`, `{situacao}`, `{acao}` e (quando informado) `{prazo}` pelos valores recebidos em passagem única, de modo que chaves literais presentes nos dados informados pelo usuário (ex.: `"{id}"`) não sejam interpretadas nem causem erro.
4. Não altere o conteúdo dos dados recebidos (eles já chegam normalizados e pontuados).
5. Caso reste qualquer marcador pendente no formato `{nome}` oriundo do `texto_base` após a substituição, lance `ValueError`.
6. Retorne a tupla `(assunto, corpo)` sem espaços ou quebras extras nas extremidades. Não altere nenhum outro arquivo do repositório.

Exemplos de referência:
- Texto-base:
  `"ASSUNTO: Aviso — {ativo}\n\nCORPO:\nOlá {destinatario},\n\nSituação: {situacao}\n\nAção: {acao}\n\nPrazo: {prazo}.\n\nAtenciosamente."`
- Com prazo (`prazo="15 de dezembro de 2026"`, `situacao="Erro no campo {id}."`):
  Saída: `("Aviso — SRV-01", "Olá Ana,\n\nSituação: Erro no campo {id}.\n\nAção: Reiniciar serviço.\n\nPrazo: 15 de dezembro de 2026.\n\nAtenciosamente.")`
- Sem prazo (`prazo=None`):
  Saída: `("Aviso — SRV-01", "Olá Ana,\n\nSituação: Erro no campo {id}.\n\nAção: Reiniciar serviço.\n\nAtenciosamente.")`
```
