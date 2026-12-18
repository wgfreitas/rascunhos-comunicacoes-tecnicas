# Lista Oficial de Pacotes Aprovados (Critério S4)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Status:** Lista auditada e congelada no Stage 2 (`v0.0-stage2-congelado`)

## 1. Regras de Dependências por Camada

1. **Núcleo de validação, composição e exportação em texto (`NOR`, `VAL`, `PRZ`, `MSG`, `CAR`, `MAR`, `GER`, `PON`, `EXP`, `MKD`, `HTM`, `NOM`):** deve utilizar **exclusivamente a biblioteca-padrão do Python 3.11.9**.
2. **Exportação em PDF (`PDF`):** única função do núcleo autorizada a importar biblioteca externa de geração (`fpdf2`), utilizando exclusivamente as fontes TrueType locais em `assets/fonts/`.
3. **Camada de API e esquemas (`INF-APP`, `INF-SCH`, `API-END`):** autorizada a utilizar `fastapi`, `uvicorn` e `pydantic` (além da biblioteca-padrão).
4. **Frontend (`INF-UI`, Bloco 2 e Bloco 3):** escrito estritamente em **HTML5, CSS3 e JavaScript puro (Vanilla JS / ES Modules)**, sem frameworks, sem `npm`/bundlers e sem recursos externos.
5. **Testes e auditoria (`tests/`, Bloco 4):** autorizados a utilizar `pytest`, `httpx` (requerido pelo `TestClient` do FastAPI), `pypdf` e `bandit`.
6. **Qualquer pacote fora desta lista deve ser bloqueado pelo critério `S4`** até conferência formal de existência, origem oficial e licença pelo trio.

---

## 2. Pacotes Diretos Aprovados (Python / PyPI)

| Pacote (PyPI) | Finalidade no projeto | Onde é permitido | Origem oficial conferida | Licença | Versão fixada |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `fastapi` | Construção da API HTTP local e servimento de arquivos estáticos | `backend/app.py`, `backend/rotas.py`, `tests/` | https://pypi.org/project/fastapi/ | MIT | `0.168.2` |
| `uvicorn` | Servidor ASGI local (`127.0.0.1:8000`) | Execução CLI local | https://pypi.org/project/uvicorn/ | BSD-3-Clause | `0.58.0` |
| `pydantic` | Esquemas de validação e serialização JSON da API | `backend/schemas.py`, `backend/rotas.py` | https://pypi.org/project/pydantic/ | MIT | `2.14.4` |
| `fpdf2` | Geração de arquivos PDF em memória com suporte UTF-8 | Apenas tarefa `PDF` (`backend/exportacao.py`) | https://pypi.org/project/fpdf2/ | LGPL-3.0 | `2.9.0` |
| `pytest` | Execução da suíte de testes automatizados | `tests/` e `pesquisa/piloto/` | https://pypi.org/project/pytest/ | MIT | `9.2.0` |
| `httpx` | Cliente HTTP exigido pelo `fastapi.testclient.TestClient` | `tests/test_health.py`, `tests/test_api.py` | https://pypi.org/project/httpx/ | BSD-3-Clause | `0.29.0` |
| `pypdf` | Extração de texto e contagem de páginas de PDF nos testes | `tests/test_exportacao.py`, `tests/test_api.py` | https://pypi.org/project/pypdf/ | BSD-3-Clause | `7.4.1` |
| `bandit` | Análise estática de segurança do código Python antes da execução | Ferramenta de auditoria (CLI) | https://pypi.org/project/bandit/ | Apache-2.0 | `1.9.4` |

### Pacote condicional para tarefa opcional (`TST-E2E`)
- Caso a decisão pós-piloto (`pesquisa/decisao_escopo_pos_piloto.md`) inclua a tarefa opcional **`TST-E2E`**, fica previamente conferido o pacote **`pytest-playwright` / `playwright`** (https://pypi.org/project/playwright/, licença Apache-2.0), restrito exclusivamente a `tests/test_e2e.py` contra `http://127.0.0.1:8000`. Se `TST-E2E` não for adotada, nenhum pacote de automação de navegador será instalado.

---

## 3. Recursos Tipográficos Locais Embutidos

| Arquivo | Finalidade | Origem | Licença |
| :--- | :--- | :--- | :--- |
| `assets/fonts/DejaVuSans.ttf` | Fonte UTF-8 regular para geração de PDF (sem acesso a fontes do SO) | Projeto DejaVu Fonts | Licença DejaVu / Bitstream Vera |
| `assets/fonts/DejaVuSans-Bold.ttf` | Fonte UTF-8 negrito para destaque do assunto no PDF | Projeto DejaVu Fonts | Licença DejaVu / Bitstream Vera |

---

## 4. Registro de Conferência
- **Data da conferência e atualização:** `17/12/2026`
- **Integrantes responsáveis:** `Daniel`, `Maria Eduarda`, `Wagner`
