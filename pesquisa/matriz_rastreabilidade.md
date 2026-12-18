# Matriz de Rastreabilidade e Verificação do Produto (Requisitos A1–A6)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Finalidade:** Ligar cada requisito de aceitação (`A1–A6`) às tarefas, testes automatizados (`pytest`), roteiros de verificação (`RV-*`), resultados observados e versão aceita (`v0.1`), conforme Quadro 1 (item `c`) e Seção 6.5.

| Requisito | Tarefas vinculadas | Testes `pytest` / Roteiros `RV-*` | Resultado | Versão / Commit |
| :--- | :--- | :--- | :--- | :--- |
| **Infraestrutura Base (Bloco 0)** | `INF-APP`, `INF-SCH`, `INF-UI` *(preparação manual Stage 2)* | `tests/test_health.py`, `RV-INF-APP`, `RV-INF-SCH`, `RV-INF-UI` (`docs/bloco0_referencia_manual.md`) | Implementado na preparação; validar nas 3 máquinas antes da tag congelada | `v0.0-stage2-congelado` |
| **A1 — Modelos** | `CAR`, `MAR`, `API-END`, `UI-FRM`, `INT-GER` | `tests/test_composicao.py` (`test_car_*`, `test_mar_*`), `tests/test_api.py`, `RV-API-END`, `RV-UI-FRM`, `RV-INT-GER` | *Pendente (Stage 3/4)* | *Pendente* |
| **A2 — Entradas** | `NOR`, `VAL`, `PRZ`, `MSG`, `INF-SCH`, `API-END`, `UI-FRM`, `INT-GER` | `tests/test_validacao.py` (`test_nor_*`, `test_val_*`, `test_prz_*`, `test_msg_*`), `tests/test_api.py`, `RV-UI-FRM`, `RV-INT-GER` | *Pendente (Stage 3/4)* | *Pendente* |
| **A3 — Composição** | `NOR`, `MAR`, `GER`, `PON`, `API-END` | `tests/test_composicao.py` (`test_ger_*`, `test_pon_*`), `tests/test_api.py` (cenários C1–C6 e CF-04) | *Pendente (Stage 3/4)* | *Pendente* |
| **A4 — Saída** | `EXP`, `MKD`, `HTM`, `PDF`, `NOM`, `API-END`, `UI-PRV`, `UI-EXP`, `INT-DWN` | `tests/test_exportacao.py`, `tests/test_api.py`, `RV-UI-PRV`, `RV-UI-EXP`, `RV-INT-DWN` + inspeção em editor, navegador e leitor PDF | *Pendente (Stage 3/4)* | *Pendente* |
| **A5 — Operação** | `INF-APP`, `INF-UI`, `UI-LAY`, `INT-SES` (se adotada) | `tests/test_health.py`, auditoria `S1–S6` + `bandit -r backend/ tests/ -ll`, `RV-INF-APP`, `RV-UI-LAY`, `RV-INT-SES` | *Parcial (Bloco 0 pronto; concluir nos Blocos 2/3)* | *Pendente* |
| **A6 — Reprodução** | Todo o repositório (`README.md`, `requirements.txt`, `assets/`, `templates/`, `tests/`) | Execução independente por outro integrante em máquina distinta (checklist da Seção 5 do `README.md`) | *Pendente (Stage 4)* | *Pendente* |
