# Contratos HTTP e JSON da API Local (Base Congelada)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Status:** Contrato congelado antes da primeira sessão de codificação (`v0.0-stage2-congelado`)
- **Origem:** Seção 6.4 ("Base congelada") e Quadro 2 (`INF-APP`, `INF-SCH`, `API-END`, `INT-GER`, `INT-DWN`, `TST-API`)

---

## 1. Convenções Gerais

- **Origem e servidor local:** `http://127.0.0.1:8000` (mesma origem para a página web em `/` e para as rotas da API).
- **Codificação de caracteres:** `UTF-8` em todas as entradas e saídas JSON e nos formatos textuais exportados.
- **Ordem fixa dos campos do formulário (6 campos):**
  1. `modelo` — Rótulo: `"Modelo de comunicação"` (obrigatório)
  2. `destinatario` — Rótulo: `"Destinatário"` (obrigatório)
  3. `ativo` — Rótulo: `"Ativo ou referência"` (obrigatório)
  4. `situacao` — Rótulo: `"Situação"` (obrigatório)
  5. `acao` — Rótulo: `"Ação ou solicitação"` (obrigatório)
  6. `prazo` — Rótulo: `"Prazo de retorno"` (opcional; quando preenchido, formato estrito `dd/mm/aaaa` >= data de referência)
  - Campo adicional exclusivo da rota de exportação:
  7. `formato` — Rótulo: `"Formato de exportação"` (`"txt"`, `"md"`, `"html"` ou `"pdf"`)

---

## 2. Pipeline Obrigatório de Processamento no Backend (`API-END`)

Tanto `POST /api/rascunhos/gerar` quanto `POST /api/rascunhos/exportar` executam exatamente a mesma sequência determinística:

1. **Normalização (`NOR`):** aplicar `normalizar_campo` sobre `modelo`, `destinatario`, `ativo`, `situacao`, `acao` e (se for string não nula) `prazo` — tratando `None` como `""` para os campos obrigatórios e preservando `None` quando `prazo` estiver vazio após normalização.
2. **Validação de obrigatoriedade (`VAL`):** executar `validar_campos` sobre o dicionário normalizado, obtendo `reprovados: dict[str, str]` (com `"obrigatorio"` nos campos obrigatórios faltantes/vazios).
3. **Validação do identificador de modelo (`CAR`):** carregar os três textos-base de `templates/` com `carregar_textos_base`. Se `modelo` não estiver em `reprovados` mas não corresponder a uma das 3 chaves válidas (`01_solicitacao_informacoes`, `02_acao_preventiva`, `03_solicitacao_retorno`), registrar `reprovados["modelo"] = "Selecione um modelo de comunicação válido."`.
4. **Validação e formatação do prazo (`PRZ`):** obter a data local via `obter_data_hoje()` (definida em `backend/rotas.py`) e chamar `validar_e_formatar_prazo(prazo_normalizado, data_hoje)`. Se lançar `ValueError`, capturar a exceção e registrar `reprovados["prazo"] = str(exc)`.
5. **Validação do formato (apenas em `/api/rascunhos/exportar`):** normalizar `formato` em minúsculas sem espaços nas pontas; se ausente ou fora de `{"txt", "md", "html", "pdf"}`, registrar `reprovados["formato"] = "Selecione um formato válido (txt, md, html ou pdf)."`.
6. **Retorno de erro de validação (`422`):** se `reprovados` não estiver vazio, chamar `montar_mensagem_erro(reprovados)` (`MSG`) e responder com **HTTP `422 Unprocessable Entity`** no formato `ErroValidacaoResponse`.
7. **Conferência do texto-base (`MAR`):** conferir o `conteudo` do texto-base selecionado com `conferir_marcadores`; caso haja marcadores ausentes, desconhecidos ou malformados, responder HTTP `500`.
8. **Pontuação final de frases (`PON`):** aplicar `fechar_frase` exclusivamente sobre `situacao` e `acao` (pois `destinatario` é seguido de vírgula no texto-base, `ativo` é identificador/nome no assunto e no meio de frase, e `prazo` já possui ponto final no texto-base).
9. **Composição (`GER`):** chamar `compor_comunicacao(texto_base, destinatario, ativo, situacao_pontuada, acao_pontuada, prazo_extenso)` obtendo `(assunto, corpo)`.
10. **Saída:**
    - Em `/api/rascunhos/gerar`: devolver HTTP `200` com `RascunhoGeradoResponse`.
    - Em `/api/rascunhos/exportar`: gerar os `bytes` com `preparar_txt` (`EXP`), `preparar_markdown` (`MKD`), `preparar_html` (`HTM`) ou `preparar_pdf` (`PDF`, usando `FONTE_REGULAR` e `FONTE_NEGRITO`), gerar o nome com `nomear_arquivo(modelo, ativo, data_hoje, formato)` (`NOM`) e devolver HTTP `200` com cabeçalhos de download.

---

## 3. Especificação das Rotas

### 3.1. `GET /health`
Verifica disponibilidade do servidor local.

- **Resposta `200 OK` (`application/json`):**
```json
{
  "status": "ok"
}
```

---

### 3.2. `GET /api/modelos`
Lista os três modelos fixos disponíveis em `templates/` na ordem oficial (`01`, `02`, `03`).

- **Resposta `200 OK` (`application/json` — `ListaModelosResponse`):**
```json
{
  "modelos": [
    {
      "id": "01_solicitacao_informacoes",
      "titulo": "Solicitação de informações"
    },
    {
      "id": "02_acao_preventiva",
      "titulo": "Sugestão de ação preventiva"
    },
    {
      "id": "03_solicitacao_retorno",
      "titulo": "Solicitação de retorno"
    }
  ]
}
```

---

### 3.3. `POST /api/rascunhos/gerar`
Valida os seis campos do formulário e compõe o assunto e o corpo do rascunho.

- **Requisição (`application/json` — `RascunhoRequest`):**
```json
{
  "modelo": "01_solicitacao_informacoes",
  "destinatario": "Equipe de Banco de Dados",
  "ativo": "SRV-DB-01",
  "situacao": "Uso de disco atingiu 92% na partição /var/lib/postgresql",
  "acao": "Confirmar janela para limpeza dos arquivos temporários",
  "prazo": "20/12/2026"
}
```
*(Nota: `prazo` pode ser `null`, `""` ou omitido.)*

- **Resposta `200 OK` (`application/json` — `RascunhoGeradoResponse`):**
```json
{
  "modelo": "01_solicitacao_informacoes",
  "assunto": "Solicitação de informações — SRV-DB-01",
  "corpo": "Prezado(a) Equipe de Banco de Dados,\n\nEscrevemos a você sobre o ativo SRV-DB-01, acompanhado pela equipe de operações de TI.\n\nSituação: Uso de disco atingiu 92% na partição /var/lib/postgresql.\n\nSolicitamos: Confirmar janela para limpeza dos arquivos temporários.\n\nPrazo para retorno: 20 de dezembro de 2026.\n\nAtenciosamente,\n\nEquipe de Operações de TI — Empresa Fictícia S.A.",
  "prazo_formatado": "20 de dezembro de 2026"
}
```
*(Quando sem prazo, `"prazo_formatado": null` e a linha `"Prazo..."` é omitida do `corpo` sem linhas em branco extras.)*

- **Resposta `422 Unprocessable Entity` (`application/json` — `ErroValidacaoResponse`):**
```json
{
  "resumo": "Preencha corretamente os campos: Destinatário e Prazo de retorno.",
  "erros_por_campo": {
    "destinatario": "O campo Destinatário é obrigatório.",
    "prazo": "Data inválida no calendário: 31/02/2026."
  }
}
```

---

### 3.4. `POST /api/rascunhos/exportar`
Valida os seis campos e o formato solicitado, compõe o rascunho e devolve o arquivo para download.

- **Requisição (`application/json` — `ExportacaoRequest`):**
```json
{
  "modelo": "01_solicitacao_informacoes",
  "destinatario": "Equipe de Banco de Dados",
  "ativo": "SRV-DB-01",
  "situacao": "Uso de disco atingiu 92% na partição /var/lib/postgresql",
  "acao": "Confirmar janela para limpeza dos arquivos temporários",
  "prazo": "20/12/2026",
  "formato": "pdf"
}
```

- **Resposta `200 OK` (corpo binário com os `bytes` do arquivo):**
  - Cabeçalho `Content-Disposition`: `attachment; filename="01-solicitacao-informacoes_srv-db-01_2026-12-10.pdf"`
  - Cabeçalho `Content-Type` conforme `formato`:
    - `"txt"` → `text/plain; charset=utf-8`
    - `"md"` → `text/markdown; charset=utf-8`
    - `"html"` → `text/html; charset=utf-8`
    - `"pdf"` → `application/pdf`

- **Resposta `422 Unprocessable Entity` (`application/json` — `ErroValidacaoResponse`):**
  Mesmo contrato JSON padronizado (`resumo` + `erros_por_campo`), incluindo a chave `"formato"` caso o formato informado seja inválido ou vazio.

---

### 3.5. Tratamento Padrão de Erros (`INF-APP`)
1. **`RequestValidationError` do FastAPI/Pydantic (ex.: JSON malformado ou tipo incompatível em campo):** interceptado em `backend/app.py` para responder sempre **HTTP `422`** no esquema `ErroValidacaoResponse` (`{"resumo": "...", "erros_por_campo": {...}}`), em português, sem expor o payload padrão em inglês do FastAPI.
2. **Erro interno inesperado (`Exception` / ausência de template):** interceptado para responder **HTTP `500`** com `{"resumo": "Erro interno ao processar a solicitação no servidor local."}` (`ErroInternoResponse`), sem expor stack trace ao navegador.
