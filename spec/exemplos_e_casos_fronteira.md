# Exemplos Canônicos e Casos de Fronteira Congelados

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Status:** Material redigido sem GenAI, revisado e congelado antes do primeiro pedido de código (`v0.0-stage2-congelado`)
- **Data de referência padrão nos testes:** `10/12/2026` (`date(2026, 12, 10)`)

---

## 1. Seis Cenários Canônicos de Referência (3 Modelos × Com e Sem Prazo)

### Cenário C1 — Modelo 01 (`01_solicitacao_informacoes`) COM prazo
- **Entrada:**
  - `modelo`: `"01_solicitacao_informacoes"`
  - `destinatario`: `"Equipe de Banco de Dados"`
  - `ativo`: `"SRV-DB-01"`
  - `situacao`: `"Uso de disco atingiu 92% na partição /var/lib/postgresql"`
  - `acao`: `"Confirmar janela para limpeza dos arquivos temporários"`
  - `prazo`: `"20/12/2026"`
- **Saída esperada:**
  - `assunto`: `"Solicitação de informações — SRV-DB-01"`
  - `prazo_formatado`: `"20 de dezembro de 2026"`
  - `corpo`:
    ```text
    Prezado(a) Equipe de Banco de Dados,

    Escrevemos a você sobre o ativo SRV-DB-01, acompanhado pela equipe de operações de TI.

    Situação: Uso de disco atingiu 92% na partição /var/lib/postgresql.

    Solicitamos: Confirmar janela para limpeza dos arquivos temporários.

    Prazo para retorno: 20 de dezembro de 2026.

    Atenciosamente,

    Equipe de Operações de TI — Empresa Fictícia S.A.
    ```
  - `nome_arquivo` (`txt`, `data_ref = 2026-12-10`): `"01-solicitacao-informacoes_srv-db-01_2026-12-10.txt"`

### Cenário C2 — Modelo 01 (`01_solicitacao_informacoes`) SEM prazo
- **Entrada:** mesmos dados de C1, com `prazo`: `null` (ou `""`).
- **Saída esperada:**
  - `assunto`: `"Solicitação de informações — SRV-DB-01"`
  - `prazo_formatado`: `null`
  - `corpo`: idêntico a C1, porém **sem** o parágrafo `"Prazo para retorno: ..."` e **sem** três quebras de linha consecutivas (`\n\n\n`).

### Cenário C3 — Modelo 02 (`02_acao_preventiva`) COM prazo e pergunta em `acao`
- **Entrada:**
  - `modelo`: `"02_acao_preventiva"`
  - `destinatario`: `"Coordenação do Portal Aurora"`
  - `ativo`: `"Portal de Fornecedores Aurora"`
  - `situacao`: `"Certificado TLS expira em 15 dias no balanceador externo..."`
  - `acao`: `"Podemos agendar a renovação preventiva do certificado?"`
  - `prazo`: `"15/12/2026"`
- **Saída esperada:**
  - `assunto`: `"Sugestão de ação preventiva — Portal de Fornecedores Aurora"`
  - `situacao` após `PON`: `"Certificado TLS expira em 15 dias no balanceador externo."`
  - `acao` após `PON`: `"Podemos agendar a renovação preventiva do certificado?"` (preserva `?`)
  - `prazo_formatado`: `"15 de dezembro de 2026"`

### Cenário C4 — Modelo 02 (`02_acao_preventiva`) SEM prazo
- **Entrada:** mesmos dados de C3, com `prazo`: `"   "`.
- **Saída esperada:** `prazo_formatado`: `null`, linha `"Prazo sugerido para retorno:"` omitida sem linhas em branco extras.

### Cenário C5 — Modelo 03 (`03_solicitacao_retorno`) COM prazo no ano seguinte
- **Entrada:**
  - `modelo`: `"03_solicitacao_retorno"`
  - `destinatario`: `"Responsável pela Rede Interna"`
  - `ativo`: `"FW-BORDA-02"`
  - `situacao`: `"Chamado de revisão de regras de firewall aberto na semana anterior;"`
  - `acao`: `"Envio do parecer técnico sobre a porta 8443"`
  - `prazo`: `"05/01/2027"`
- **Saída esperada:**
  - `assunto`: `"Solicitação de retorno — FW-BORDA-02"`
  - `situacao` após `PON`: `"Chamado de revisão de regras de firewall aberto na semana anterior."`
  - `acao` após `PON`: `"Envio do parecer técnico sobre a porta 8443."`
  - `prazo_formatado`: `"5 de janeiro de 2027"` (sem zero à esquerda no dia)

### Cenário C6 — Modelo 03 (`03_solicitacao_retorno`) SEM prazo
- **Entrada:** mesmos dados de C5, com `prazo`: `null`.
- **Saída esperada:** `prazo_formatado`: `null`, linha `"Prazo para retorno desejado:"` omitida sem linhas em branco extras.

---

## 2. Catálogo de Casos de Fronteira Obrigatórios (Núcleo e `TST-API`)

| ID | Categoria de fronteira | Entrada de teste | Comportamento esperado |
| :--- | :--- | :--- | :--- |
| **CF-01** | Campo obrigatório só com espaços/tabs | `destinatario = "   \t\n  "` | Rejeitado em `VAL` / HTTP `422` com `erros_por_campo["destinatario"]` |
| **CF-02** | Campo só com caracteres invisíveis Unicode | `ativo = " \u200b\u200c\u200d\ufeff\u2060\u00ad "` | Após `NOR` vira `""`; rejeitado em `VAL` / HTTP `422` |
| **CF-03** | Acentos decompostos (NFD) + símbolos UTF-8 | `"Aten\u0063\u0327a\u0303o — Módulo §1º (€ 50)"` | Convertido para NFC e preservado nos 4 formatos (TXT, MD, HTML, PDF) |
| **CF-04** | Chaves literais nos dados do usuário | `situacao = "Falha no parâmetro {id} do payload"` | `GER` substitui em passagem única sem interpretar `{id}` nem lançar erro |
| **CF-05** | Prazo igual à data de referência | `prazo = "10/12/2026"` (`data_ref = 10/12/2026`) | Aceito (`"10 de dezembro de 2026"`) |
| **CF-06** | Prazo passado (1 dia antes) | `prazo = "09/12/2026"` (`data_ref = 10/12/2026`) | Rejeitado (`ValueError` em `PRZ` / HTTP `422` em `erros_por_campo["prazo"]`) |
| **CF-07** | Datas impossíveis e bissexto secular | `"31/02/2026"`, `"29/02/2025"`, `"29/02/2100"` | Rejeitadas (`ValueError` / HTTP `422`); `"29/02/2028"` é aceita |
| **CF-08** | Prazo fora do formato `dd/mm/aaaa` | `"2026-12-15"`, `"5/1/2027"`, `"15/12/26"` | Rejeitados (`ValueError` / HTTP `422`) |
| **CF-09** | Caracteres especiais de Markdown | `assunto/corpo` com `*`, `_`, `#`, `` ` ``, `[v2]`, `>`, `- item` | Escapados com `\` em `MKD`; hífen interno (`SRV-01`) não é escapado |
| **CF-10** | Caracteres especiais e tags HTML | `situacao = 'Erro na tag <script> & atributo "x"'` | Convertidos em entidades (`&lt;script&gt;`, `&amp;`, `&quot;`) em `HTM`, sem `<script>` executável |
| **CF-11** | Ativo com caracteres inseguros / > 40 chars | `"Sistema / Produção: #1 <Teste>"` ou `"> 40 chars"` ou `"///:::***"` | `NOM` gera slug ASCII seguro `<= 40` chars sem hífen final, ou `"ativo"` se vazio |
| **CF-12** | Texto longo ultrapassando 1 página no PDF | `situacao` / `corpo` com mais de 120 frases repetidas | `PDF` gera `>= 2` páginas válidas (conferidas via `pypdf`) preservando acentos e símbolos |
| **CF-13** | Modelo ou formato inexistente na API | `modelo = "99_invalido"` ou `formato = "docx"` | Rejeitado com HTTP `422` estruturado em `ErroValidacaoResponse` |
