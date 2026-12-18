# Contrato e Prompt Congelado — `API-END`

- **Bloco:** Bloco 1 — Backend: exportação e API
- **Arquivo-alvo:** `backend/rotas.py`
- **Dependências permitidas:** Biblioteca-padrão do Python + `fastapi` + `pydantic` + módulos internos `backend.schemas`, `backend.validacao`, `backend.composicao`, `backend.exportacao`
- **Verificação:** Roteiro `RV-API-END` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `backend/rotas.py` em Python 3.11.9 para expor as rotas HTTP da API local no `router = APIRouter(prefix="/api", tags=["rascunhos"])`, mantendo as constantes `PASTA_TEMPLATES`, `FONTE_REGULAR`, `FONTE_NEGRITO` e a função `obter_data_hoje()`.

Rotas e regras obrigatórias (conforme `spec/contratos_api.md`):
1. `GET /api/modelos`:
   - Carrega os textos-base com `carregar_textos_base(PASTA_TEMPLATES)` e retorna HTTP 200 (`ListaModelosResponse`) contendo `{"modelos": [{"id": ..., "titulo": ...}, ...]}` na ordem oficial dos três modelos.
2. `POST /api/rascunhos/gerar`:
   - Recebe `RascunhoRequest` (`modelo`, `destinatario`, `ativo`, `situacao`, `acao`, `prazo`).
   - Aplica `normalizar_campo` sobre os campos recebidos (tratando `None` como `""` nos 5 obrigatórios; se `prazo` ficar vazio após normalizar, trate-o como `None`).
   - Chama `validar_campos` para obter `reprovados: dict[str, str]`.
   - Carrega os modelos com `carregar_textos_base(PASTA_TEMPLATES)`; se `modelo` não estiver em `reprovados` mas não existir no dicionário de modelos, adiciona `reprovados["modelo"] = "Selecione um modelo de comunicação válido."`.
   - Valida `prazo` com `validar_e_formatar_prazo(prazo_norm, obter_data_hoje())`; se lançar `ValueError`, captura e registra `reprovados["prazo"] = str(exc)`.
   - Se `reprovados` não estiver vazio, monta o erro com `montar_mensagem_erro(reprovados)` e retorna `JSONResponse(status_code=422, content=erro)`.
   - Confere o texto-base com `conferir_marcadores`; aplica `fechar_frase` apenas sobre `situacao` e `acao`; compõe `(assunto, corpo)` com `compor_comunicacao` e retorna HTTP 200 (`RascunhoGeradoResponse`) com `modelo`, `assunto`, `corpo` e `prazo_formatado`.
3. `POST /api/rascunhos/exportar`:
   - Recebe `ExportacaoRequest` (os 6 campos + `formato`).
   - Executa a mesma validação dos 6 campos acima e também valida `formato` (normalizado em minúsculas sem espaços): se vazio ou fora de `{"txt", "md", "html", "pdf"}`, registra `reprovados["formato"] = "Selecione um formato válido (txt, md, html ou pdf)."`. Se houver qualquer reprovação, retorna HTTP 422 com `montar_mensagem_erro(reprovados)`.
   - Gera os `bytes` com `preparar_txt`, `preparar_markdown`, `preparar_html` ou `preparar_pdf(..., FONTE_REGULAR, FONTE_NEGRITO)`.
   - Gera o nome seguro com `nomear_arquivo(modelo, ativo, obter_data_hoje(), formato)`.
   - Retorna `Response` HTTP 200 com `media_type` exato (`text/plain; charset=utf-8`, `text/markdown; charset=utf-8`, `text/html; charset=utf-8` ou `application/pdf`) e cabeçalho `Content-Disposition: attachment; filename="<nome_arquivo>"`.
4. Não altere nenhum outro arquivo do repositório.
```
