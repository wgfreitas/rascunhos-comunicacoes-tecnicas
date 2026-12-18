# Registro de Implementação Manual de Referência — Bloco 0 (Preparação Stage 2)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Enquadramento metodológico:** Seção 6.3 e Seção 6.4 do Projeto de Pesquisa atualizado (`2026-12-16`), que preveem a execução das três tarefas de infraestrutura do **Bloco 0 (`INF-APP`, `INF-SCH` e `INF-UI`)** pelo próprio grupo na preparação da base congelada, fora da unidade de análise da GenAI, quando adotado esse recorte após o piloto.
- **Verificação automatizada:** `pytest tests/test_health.py` e `bandit -r backend/ tests/ -ll`.

---

## 1. Mapa de Artefatos Implementados no Bloco 0

| Tarefa | Arquivo(s) implementado(s) | Resumo da implementação conforme contrato congelado |
| :--- | :--- | :--- |
| **`INF-APP`** | `backend/app.py` | Instancia `app = FastAPI(...)`, mantém `GET /health` (`200`), registra `backend.rotas.router` (`/api`), intercepta `RequestValidationError` (`422` em português com `resumo` e `erros_por_campo` ordenados) e `Exception` (`500` em português sem stack trace), e monta `StaticFiles(directory="frontend", html=True)` em `"/"` na mesma origem local. |
| **`INF-SCH`** | `backend/schemas.py` | Define em Pydantic v2 os 8 modelos do contrato: `ModeloItem`, `ListaModelosResponse`, `RascunhoRequest` (6 campos opcionais na camada de transporte para delegar obrigatoriedade à validação em português), `RascunhoGeradoResponse`, `ExportacaoRequest`, `ExportacaoResultado`, `ErroValidacaoResponse` e `ErroInternoResponse`. |
| **`INF-UI`** | `frontend/index.html`<br>`frontend/styles.css`<br>`frontend/api.js` | Cria a casca HTML5 (`lang="pt-BR"`, UTF-8, cabeçalho e contêiner `.painel-duas-colunas` pronto para `UI-LAY`), define os tokens CSS `:root` e estilos-base sem `@import` externo, e implementa `listarModelos()`, `gerarRascunho(dados)` e `exportarRascunho(dadosComFormato)` via `fetch` local tratando `200`, `422`, extração de `Content-Disposition` e erro de conexão (`erro.tipo = "conexao"`). |

---

## 2. Conferência contra os Roteiros Congelados (`spec/roteiros_verificacao.md`)

### `RV-INF-APP`
- [x] **INF-APP-01:** `GET /health` responde HTTP `200` com `{"status": "ok"}`.
- [x] **INF-APP-02:** `backend.rotas.router` registrado sob `/api`.
- [x] **INF-APP-03:** `GET /`, `/styles.css` e `/api.js` servidos na mesma origem local sem bloquear `/health` nem `/api/*`.
- [x] **INF-APP-04:** `RequestValidationError` retorna HTTP `422` estruturado em português (`ErroValidacaoResponse`).
- [x] **INF-APP-05:** `Exception` inesperada retorna HTTP `500` estruturado em português (`ErroInternoResponse`), sem stack trace.

### `RV-INF-SCH`
- [x] **INF-SCH-01:** `ModeloItem` e `ListaModelosResponse` definidos.
- [x] **INF-SCH-02:** `RascunhoRequest` contempla os 6 campos sem disparar mensagens em inglês para strings vazias/nulas.
- [x] **INF-SCH-03:** `RascunhoGeradoResponse` definido com `prazo_formatado: str | None = None`.
- [x] **INF-SCH-04:** `ExportacaoRequest` e `ExportacaoResultado` definidos.
- [x] **INF-SCH-05:** `ErroValidacaoResponse` e `ErroInternoResponse` definidos.

### `RV-INF-UI`
- [x] **INF-UI-01:** `frontend/index.html` válido em HTML5 (`lang="pt-BR"`, UTF-8), zero URLs externas (`S2`).
- [x] **INF-UI-02:** `frontend/styles.css` com todas as variáveis `:root` do protótipo visual e zero `@import` externo.
- [x] **INF-UI-03:** `frontend/api.js` exporta `listarModelos`, `gerarRascunho` e `exportarRascunho` usando rotas relativas `/api/...`.
- [x] **INF-UI-04:** `frontend/api.js` trata `200`, `422`, `Content-Disposition` (`filename` e `filename*`) e falha de conexão (`erro.tipo = "conexao"`).
