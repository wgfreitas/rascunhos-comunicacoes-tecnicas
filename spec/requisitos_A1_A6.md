# Requisitos de Aceitação do Protótipo (A1–A6)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Autores:** Daniel Moreira Cardoso, Maria Eduarda Silva Borba e Wagner Luís Cardozo Gomes de Freitas
- **Status:** Especificação de referência para congelamento no Stage 2 (`v0.0-stage2-congelado`)
- **Origem:** Quadro 3 (Seção 6.4) do Projeto de Pesquisa atualizado (2026-12-16)

---

## 1. Requisitos de Aceitação

| Requisito | Critério de aceitação resumido | Tarefas / Artefatos relacionados | Forma principal de verificação |
| :--- | :--- | :--- | :--- |
| **A1 — Modelos** | Selecionar corretamente cada um dos três textos-base (`01_solicitacao_informacoes`, `02_acao_preventiva` e `03_solicitacao_retorno`). | `CAR`, `MAR`, `API-END`, `UI-FRM`, `INT-GER`, `templates/*.txt` | Testes automatizados (`pytest`), `TST-API` e roteiros `RV-UI-FRM` / `RV-INT-GER` |
| **A2 — Entradas** | Rejeitar campos obrigatórios vazios ou só com espaços e prazo inválido (formato diferente de `dd/mm/aaaa`, data impossível ou data passada); aceitar prazo ausente. | `NOR`, `VAL`, `PRZ`, `MSG`, `INF-SCH`, `API-END`, `UI-FRM`, `INT-GER` | Testes parametrizados (`pytest`), `TST-API` (HTTP 422) e roteiro `RV-INT-GER` |
| **A3 — Composição** | Preservar os dados informados, admitidos apenas a normalização feita em `NOR` e o ajuste de pontuação feito em `PON`; não deixar marcadores pendentes; omitir o prazo ausente, sem linhas em branco extras. | `NOR`, `MAR`, `GER`, `PON`, `API-END` | Testes parametrizados (`pytest`) e `TST-API` contra os 6 cenários canônicos |
| **A4 — Saída** | Exibir e exportar o mesmo assunto e o mesmo corpo nos quatro formatos (TXT, Markdown, HTML e PDF), sem perda de acentos e símbolos; os três formatos de texto, em UTF-8. | `EXP`, `MKD`, `HTM`, `PDF`, `NOM`, `API-END`, `UI-PRV`, `UI-EXP`, `INT-DWN` | Testes automatizados (`pytest` + `pypdf`), `TST-API`, roteiro `RV-INT-DWN` e abertura manual dos 4 arquivos |
| **A5 — Operação** | Executar localmente, sem IA em tempo de uso, envio de mensagens, banco de dados ou histórico gravado no servidor; o único histórico admitido é o da tarefa opcional `INT-SES`, guardado apenas no navegador (`localStorage`). | `backend/`, `frontend/`, `INF-APP`, `INT-SES` (opcional) | Inspeção de código, critérios `S1–S6`, Bandit e operação local em `http://127.0.0.1:8000` |
| **A6 — Reprodução** | Permitir que outro integrante execute os exemplos e os testes seguindo as instruções do repositório. | `README.md`, `requirements.txt`, `assets/fonts/`, `tests/` | Reprodução independente em outro ambiente do trio (Stage 4) |

---

## 2. Escopo Explicitamente Excluído

Não fazem parte do protótipo nem dos critérios de aceitação:

- Autenticação ou múltiplos usuários;
- Banco de dados ou histórico gravado no servidor;
- Editor de modelos ou integrações institucionais;
- Geração livre de texto por IA em tempo de uso;
- Envio real de e-mails ou mensagens;
- Exportação em DOCX;
- Bibliotecas ou recursos externos no frontend (CDNs, frameworks JS/CSS ou fontes remotas);
- Implantação comercial, segurança em produção ou estudo com usuários externos.

---

## 3. Regra de Verificação do Produto (Stage 4)

A aceitação da versão `0.1` exige cumulativamente:
1. Preenchimento completo da matriz `requisito – teste/roteiro – resultado – versão` (`pesquisa/matriz_rastreabilidade.md`);
2. Comprovação dos requisitos **A1–A6** pela suíte `pytest` (núcleo e API), pelos roteiros de verificação da interface/integração e pela reprodução independente por outro integrante em outro ambiente, com servidor local iniciado e abertura dos quatro formatos exportados em editor de texto, navegador e leitor de PDF;
3. Exame da força da suíte de testes (incluindo `TST-API`, conferida contra os casos congelados em `spec/exemplos_e_casos_fronteira.md`) por casos de fronteira e por **teste de mutação**, com relato da proporção de defeitos introduzidos detectados.
