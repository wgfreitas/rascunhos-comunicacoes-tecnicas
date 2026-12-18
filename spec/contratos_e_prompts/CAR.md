# Contrato e Prompt Congelado — `CAR`

- **Bloco:** Bloco 1 — Backend: composição
- **Arquivo-alvo:** `backend/composicao.py` (função `carregar_textos_base`)
- **Dependências permitidas:** Exclusivamente biblioteca-padrão do Python 3.11.9
- **Verificação:** `pytest tests/test_composicao.py -k test_car`

---

## Prompt Congelado

```text
Edite exclusivamente a função `carregar_textos_base` no arquivo `backend/composicao.py`, em Python 3.11.9, usando exclusivamente a biblioteca-padrão do Python (mantenha intactas as demais funções do arquivo):

from pathlib import Path

def carregar_textos_base(pasta: Path) -> dict[str, dict[str, str]]:

Regras obrigatórias:
1. Leia exclusivamente os três arquivos UTF-8 localizados diretamente dentro de `pasta`, mantendo esta ordem exata:
   - Arquivo `"01_solicitacao_informacoes.txt"` -> `id`: `"01_solicitacao_informacoes"`, `titulo`: `"Solicitação de informações"`
   - Arquivo `"02_acao_preventiva.txt"` -> `id`: `"02_acao_preventiva"`, `titulo`: `"Sugestão de ação preventiva"`
   - Arquivo `"03_solicitacao_retorno.txt"` -> `id`: `"03_solicitacao_retorno"`, `titulo`: `"Solicitação de retorno"`
2. Normalize todas as quebras de linha do texto lido (`\r\n` e `\r`) para `"\n"`.
3. Se algum dos três arquivos não existir em `pasta`, lance `FileNotFoundError` com mensagem clara em português citando o nome exato do arquivo ausente (ex.: `"02_acao_preventiva.txt"`).
4. Se algum dos três arquivos estiver vazio ou contiver apenas espaços/tabulações/quebras de linha, lance `ValueError` com mensagem clara em português citando o nome exato do arquivo.
5. Para cada modelo, armazene no dicionário retornado (indexado pelo `id`) um subdicionário com exatamente as três chaves `"id"`, `"titulo"` e `"conteudo"`.
6. Não acesse arquivos fora de `pasta` e não altere nenhum outro arquivo do repositório.

Exemplos de referência:
- Pasta contendo os 3 arquivos UTF-8 preenchidos:
  Saída: `{
    "01_solicitacao_informacoes": {"id": "01_solicitacao_informacoes", "titulo": "Solicitação de informações", "conteudo": "..."},
    "02_acao_preventiva": {"id": "02_acao_preventiva", "titulo": "Sugestão de ação preventiva", "conteudo": "..."},
    "03_solicitacao_retorno": {"id": "03_solicitacao_retorno", "titulo": "Solicitação de retorno", "conteudo": "..."}
  }`
- Pasta sem `"02_acao_preventiva.txt"`: lança `FileNotFoundError` citando `"02_acao_preventiva.txt"`.
- Pasta onde `"03_solicitacao_retorno.txt"` contém apenas `"   \r\n"`: lança `ValueError` citando `"03_solicitacao_retorno.txt"`.
```
