# Contrato e Prompt Congelado — `TST-API`

- **Bloco:** Bloco 4 — Testes automatizados
- **Arquivo-alvo:** `tests/test_api.py`
- **Dependências permitidas:** Biblioteca-padrão + `pytest` + `fastapi.testclient.TestClient` (`httpx`) + `pypdf`
- **Verificação:** `pytest` + conferência contra `spec/contratos_api.md` e `spec/exemplos_e_casos_fronteira.md`

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `tests/test_api.py` em Python 3.11.9, usando `pytest`, `fastapi.testclient.TestClient` e `pypdf.PdfReader`, para implementar a suíte completa de testes de contrato da API FastAPI (`backend.app:app`).

Regras obrigatórias:
1. Fixe a data de referência determinística `date(2026, 12, 10)` nos testes via `monkeypatch.setattr("backend.rotas.obter_data_hoje", lambda: date(2026, 12, 10))`.
2. Teste `GET /health` (200 e `{"status": "ok"}`) e `GET /api/modelos` (200 e os 3 modelos na ordem exata com `id` e `titulo`).
3. Teste `POST /api/rascunhos/gerar` cobrindo os 6 cenários canônicos (3 modelos com e sem prazo) definidos em `spec/exemplos_e_casos_fronteira.md`, conferindo `assunto`, `corpo` (incluindo omissão limpa da linha de prazo sem `\n\n\n`) e `prazo_formatado`.
4. Teste os casos de fronteira de validação em `POST /api/rascunhos/gerar` e `POST /api/rascunhos/exportar` (HTTP 422 com `resumo` e `erros_por_campo` na ordem do formulário): campos obrigatórios vazios/só com espaços, campo só com caracteres invisíveis Unicode, modelo inexistente, prazo passado (`09/12/2026`), datas impossíveis (`31/02/2026`, `29/02/2025`, `29/02/2100`), formato de data inválido, prazo igual à data de referência (`10/12/2026` -> 200) e formato de exportação inválido (`"docx"` -> 422).
5. Teste `POST /api/rascunhos/exportar` nos quatro formatos (`txt`, `md`, `html` e `pdf`), validando status 200, `Content-Type`, nome de arquivo seguro em `Content-Disposition` (incluindo ativo com caracteres especiais/longos) e comparando o conteúdo/texto extraído (inclusive via `PdfReader` para PDF multipágina com acentos e símbolos `—`, `§`, `º`, `€`, escape Markdown, escape de entidades HTML sem recursos externos e chaves literais `{id}`) com o assunto e o corpo esperados.
6. Não altere nenhum arquivo em `backend/`, `frontend/` ou nos demais arquivos de `tests/`.
```
