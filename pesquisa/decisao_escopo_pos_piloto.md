# Termo de Decisão de Escopo Pós-Piloto (Pré-Stage 3)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Referência metodológica:** Seção 6.3, Seção 6.4 ("Base congelada" e "Protocolo de tentativas") e Seção 6.5 ("Pré-análise")
- **Regra obrigatória:** Este documento deve ser preenchido e versionado **após a conclusão do piloto (`ENS`) e antes do primeiro pedido de código da rodada-base no Stage 3**.

---

## 1. Medição Empírica Obtida no Piloto (`pesquisa/piloto/`)

- **Data de execução do piloto (`ENS`):** `____-__-__`
- **Versão do OpenCode / Provedor / Modelo:** `OpenCode v____ | Provedor: ____ | deepseek-v4-1-flash`
- **Número de sessões testadas no piloto:** `__`
- **Tempo médio medido por sessão completa** *(cópia limpa + pedido + leitura S1–S6 + Bandit + pytest + registro completo)*: **`__ minutos`**
- **Capacidade horária disponível do trio nas Semanas 6 a 8 (Stage 3):** **`__ horas`**

### Projeção de esforço total da rodada-base
- **Cenário Máximo (26 tarefas × 5 sessões = 130 sessões):** `130 × __ min = __ horas`
- **Cenário Intermediário (21 tarefas fixas × 5 sessões = 105 sessões):** `105 × __ min = __ horas`
- **Cenário Compacto A (26 tarefas × 3 sessões = 78 sessões):** `78 × __ min = __ horas`
- **Cenário Compacto B (21 tarefas fixas × 3 sessões = 63 sessões):** `63 × __ min = __ horas`

---

## 2. Decisões Congeladas para o Stage 3

1. **Bloco 0 (`INF-APP`, `INF-SCH`, `INF-UI`):**
   - `[ ]` Incluído na rodada-base com GenAI (OpenCode) no início do Stage 3
   - `[ ]` Executado manualmente pelo grupo na preparação (fora da unidade de análise da GenAI)
2. **Tarefa opcional `INT-SES` (histórico leve em `localStorage`):**
   - `[ ]` Incluída na rodada-base
   - `[ ]` Não executada
3. **Tarefa opcional `TST-E2E` (automação ponta a ponta em navegador):**
   - `[ ]` Incluída na rodada-base *(habilita pacote `playwright` conforme `spec/pacotes_aprovados.md`)*
   - `[ ]` Não executada
4. **Número uniforme de sessões independentes por tarefa (idêntico em todas as tarefas da rodada-base):**
   - `[ ]` **5 sessões** independentes por tarefa
   - `[ ]` **3 sessões** independentes por tarefa *(registrar como limitação metodológica na Seção de Discussão do TCC, conforme Seção 6.7)*

---

## 3. Resumo Quantitativo Congelado da Rodada-Base

- **Total de tarefas na rodada-base:** `__ tarefas`
- **Sessões por tarefa:** `__ sessões`
- **Total de sessões previstas:** `__ sessões` (máximo de `__ tentativas`)
- **Justificativa da decisão pelo trio:** `<texto objetivo>`
- **Assinatura dos autores e data:** `Daniel Moreira Cardoso, Maria Eduarda Silva Borba, Wagner Luís Cardozo Gomes de Freitas — ____-__-__`
