# Termo de Decisão de Escopo Pós-Piloto (Pré-Stage 3)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Referência metodológica:** Seção 6.3, Seção 6.4 ("Base congelada" e "Protocolo de tentativas") e Seção 6.5 ("Pré-análise")
- **Regra obrigatória:** Este documento deve ser preenchido e versionado **após a conclusão do piloto (`ENS`) e antes do primeiro pedido de código da rodada-base no Stage 3**.

---

## 1. Medição Empírica Obtida no Piloto (`pesquisa/piloto/`)

- **Data de execução do piloto (`ENS`):** `2026-12-23`
- **Versão do OpenCode / Provedor / Modelo:** `OpenCode v2.6.4 | Provedor: opencode-go | deepseek-v4-1-flash`
- **Número de sessões testadas no piloto:** `3`
- **Tempo médio medido por sessão completa** *(cópia limpa + pedido + leitura S1–S6 + Bandit + pytest + registro completo)*: **`26 minutos`**
- **Capacidade horária disponível do trio nas Semanas 6 a 8 (Stage 3):** **`45 horas`**

### Projeção de esforço total da rodada-base
- **Cenário Máximo (26 tarefas × 5 sessões = 130 sessões):** `130 × 26 min = 56,33 horas`
- **Cenário Intermediário (21 tarefas fixas × 5 sessões = 105 sessões):** `105 × 26 min = 45,50 horas`
- **Cenário Compacto A (26 tarefas × 3 sessões = 78 sessões):** `78 × 26 min = 33,80 horas`
- **Cenário Compacto B (21 tarefas fixas × 3 sessões = 63 sessões):** `63 × 26 min = 27,30 horas`

---

## 2. Decisões Congeladas para o Stage 3

1. **Bloco 0 (`INF-APP`, `INF-SCH`, `INF-UI`):**
   - `[ ]` Incluído na rodada-base com GenAI (OpenCode) no início do Stage 3
   - `[X]` Executado manualmente pelo grupo na preparação (fora da unidade de análise da GenAI)
2. **Tarefa opcional `INT-SES` (histórico leve em `localStorage`):**
   - `[ ]` Incluída na rodada-base
   - `[X]` Não executada
3. **Tarefa opcional `TST-E2E` (automação ponta a ponta em navegador):**
   - `[ ]` Incluída na rodada-base *(habilita pacote `playwright` conforme `spec/pacotes_aprovados.md`)*
   - `[X]` Não executada
4. **Número uniforme de sessões independentes por tarefa (idêntico em todas as tarefas da rodada-base):**
   - `[ ]` **5 sessões** independentes por tarefa
   - `[X]` **3 sessões** independentes por tarefa *(registrar como limitação metodológica na Seção de Discussão do TCC, conforme Seção 6.7)*

---

## 3. Resumo Quantitativo Congelado da Rodada-Base

- **Total de tarefas na rodada-base:** `21 tarefas`
- **Sessões por tarefa:** `3 sessões`
- **Total de sessões previstas:** `63 sessões` (máximo de `3 tentativas` por sessão, ou `189 tentativas` no total)
- **Justificativa da decisão pelo trio:** `limite de 15 semanas para a entrega final do TCC`
- **Assinatura dos autores e data:** `Daniel Moreira Cardoso, Maria Eduarda Silva Borba, Wagner Luís Cardozo Gomes de Freitas — 2026-12-21`
