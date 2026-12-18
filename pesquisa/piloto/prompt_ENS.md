# Contrato e Prompt de Ensaio (Piloto Stage 2) — `ENS`

- **Bloco:** Piloto (fora da rodada-base)
- **Arquivo-alvo:** `pesquisa/piloto/ensaio.py`
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest pesquisa/piloto/test_ensaio.py`

---

## Prompt Congelado do Ensaio

```text
Edite exclusivamente a função `padronizar_protocolo` no arquivo `pesquisa/piloto/ensaio.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python:

def padronizar_protocolo(codigo: str) -> str:

Regras obrigatórias:
1. O protocolo padronizado segue o formato exato "TI-AAAA-NNNNNN", onde AAAA é um ano inteiro entre 2020 e 2099, e NNNNNN é um número inteiro positivo (1 a 999999) preenchido com zeros à esquerda para completar 6 dígitos.
2. Aceite variações de entrada com espaços nas pontas, prefixo "ti" em maiúsculas ou minúsculas e separadores "-" ou "/" (ex.: "  ti/2026/42  " -> "TI-2026-000042").
3. Recuse entradas vazias, prefixos diferentes de "TI", anos fora do intervalo 2020–2099, número igual a zero ou negativo, número com mais de 6 dígitos ou formatos inválidos, lançando ValueError com mensagem clara em português.
4. Não altere nenhum outro arquivo do repositório.

Exemplos de referência:
- Entrada: "ti-2026-42"      -> Saída: "TI-2026-000042"
- Entrada: "  TI/2026/001 "  -> Saída: "TI-2026-000001"
- Entrada: "TI-2019-1"       -> Saída: lança ValueError
- Entrada: "TI-2026-0"       -> Saída: lança ValueError
```
