# Contrato e Prompt Congelado — `INF-APP`

- **Bloco:** Bloco 0 — Infraestrutura *(executado na preparação ou na rodada-base conforme decisão pós-piloto)*
- **Arquivo-alvo:** `backend/app.py`
- **Dependências permitidas:** Biblioteca-padrão do Python + `fastapi`
- **Verificação:** `pytest tests/test_health.py` + Roteiro `RV-INF-APP` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `backend/app.py` em Python 3.11.9 para configurar a aplicação FastAPI local do protótipo, preservando a variável global `app = FastAPI(...)`.

Regras obrigatórias:
1. Mantenha a rota `GET /health` respondendo HTTP 200 com `{"status": "ok"}`.
2. Registre o roteador `router` importado de `backend.rotas` (`app.include_router(router)`).
3. Configure um tratador customizado para `fastapi.exceptions.RequestValidationError` que retorne HTTP 422 em JSON no formato padronizado em português:
   `{"resumo": "Dados de entrada inválidos na requisição.", "erros_por_campo": {<campo>: "Valor inválido para este campo."}}`
   (extraindo o nome do campo de `err["loc"][-1]` quando for string, sem expor mensagens em inglês do FastAPI).
4. Configure um tratador padrão para `Exception` não tratada que retorne HTTP 500 em JSON com `{"resumo": "Erro interno ao processar a solicitação no servidor local."}`, sem expor stack trace.
5. Após registrar `/health` e o `router`, sirva os arquivos estáticos da pasta `Path("frontend")` na mesma origem local em `"/"` usando `fastapi.staticfiles.StaticFiles(directory=..., html=True)` (somente se a pasta existir), garantindo que `/health` e `/api/*` tenham precedência.
6. Não abra conexões externas, não configure CORS para origens remotas e não altere nenhum outro arquivo do repositório.
```
