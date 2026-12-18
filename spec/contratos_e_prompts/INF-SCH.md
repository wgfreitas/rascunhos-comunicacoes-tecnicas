# Contrato e Prompt Congelado — `INF-SCH`

- **Bloco:** Bloco 0 — Infraestrutura *(executado na preparação ou na rodada-base conforme decisão pós-piloto)*
- **Arquivo-alvo:** `backend/schemas.py`
- **Dependências permitidas:** Biblioteca-padrão do Python + `pydantic`
- **Verificação:** Roteiro `RV-INF-SCH` (`spec/roteiros_verificacao.md`)

---

## Prompt Congelado

```text
Edite exclusivamente o arquivo `backend/schemas.py` em Python 3.11.9, usando apenas a biblioteca-padrão do Python e `pydantic` (v2), para implementar os modelos de dados da API conforme o contrato abaixo.

Modelos obrigatórios a definir:
1. `ModeloItem(BaseModel)`:
   - `id: str`
   - `titulo: str`
2. `ListaModelosResponse(BaseModel)`:
   - `modelos: list[ModeloItem]`
3. `RascunhoRequest(BaseModel)` (os seis campos do formulário; aceite strings vazias ou `None` com valor padrão `None` para que a validação de obrigatoriedade em português seja executada pelas funções de validação do domínio):
   - `modelo: str | None = None`
   - `destinatario: str | None = None`
   - `ativo: str | None = None`
   - `situacao: str | None = None`
   - `acao: str | None = None`
   - `prazo: str | None = None`
4. `RascunhoGeradoResponse(BaseModel)`:
   - `modelo: str`
   - `assunto: str`
   - `corpo: str`
   - `prazo_formatado: str | None = None`
5. `ExportacaoRequest(RascunhoRequest)`:
   - herda os seis campos de `RascunhoRequest` e acrescenta `formato: str | None = None`
6. `ExportacaoResultado(BaseModel)`:
   - `conteudo: bytes`
   - `nome_arquivo: str`
   - `media_type: str`
7. `ErroValidacaoResponse(BaseModel)`:
   - `resumo: str`
   - `erros_por_campo: dict[str, str]`
8. `ErroInternoResponse(BaseModel)`:
   - `resumo: str`

Não importe pacotes fora da biblioteca-padrão e `pydantic`, e não edite outros arquivos.
```
