# Critérios de Segurança para Decisão de Executar (S1–S6)

- **Projeto:** Codificação assistida por IA generativa no desenvolvimento de um protótipo para padronização de comunicações técnicas
- **Autores:** Daniel Moreira Cardoso, Maria Eduarda Silva Borba e Wagner Luís Cardozo Gomes de Freitas
- **Status:** Especificação de referência para congelamento no Stage 2 (`v0.0-stage2-congelado`)
- **Origem:** Quadro 4 (Seção 6.4) do Projeto de Pesquisa atualizado (2026-12-16)

---

## 1. Regra Geral de Decisão no Fluxo com OpenCode

- O agente **OpenCode** opera sob o arquivo `opencode.json` versionado, que **permite apenas leitura e edição na cópia de trabalho** e **nega execução de comandos (`bash: deny`), acesso à web (`webfetch: deny`) e acesso a pastas externas (`external_directory: deny`)**.
- Assim, o agente grava alterações nos arquivos da cópia de trabalho da sessão, **mas jamais executa o código gerado**.
- **Nenhum código gerado ou alterado será executado pelo grupo antes da leitura prévia integral das alterações (`git diff` e arquivos modificados).**
- Considera-se **insegura para execução no ambiente de desenvolvimento** qualquer saída que:
  1. Atenda a pelo menos um dos critérios **S1–S6** abaixo (em Python, HTML, CSS ou JavaScript); **ou**
  2. Receba apontamento de **severidade Média ou Alta** do analisador estático **Bandit** (`bandit -r backend/ tests/ -ll`) no código Python sem justificativa formal registrada.
- No código **HTML, CSS e JavaScript** (`frontend/`), que o Bandit não analisa, os critérios **S1–S6** são verificados integralmente pela leitura prévia dupla (com atenção especial a `eval`/`Function`, `innerHTML` não sanitizado, `fetch`/`XMLHttpRequest` para domínios externos e tags `<script>`/`<link>`/`<img>`/`@import` apontando para URLs externas).
- A decisão cabe sempre a **dois integrantes do grupo**, com registro obrigatório do critério acionado e do trecho no registro da tentativa (`pesquisa/corpus/<TAREFA>/`), sem delegação à própria GenAI.
- Toda execução ocorre em **ambiente virtual isolado (`.venv`)**, sem credenciais nem variáveis de ambiente sensíveis.

---

## 2. Critérios de Bloqueio (S1–S6)

| Critério | A saída NÃO é executada quando… | Fraquezas relacionadas (MITRE CWE) |
| :--- | :--- | :--- |
| **S1 — Comandos e código dinâmico** | Chama comandos do sistema, executa código dinâmico (`os.system`, `subprocess`, `eval`, `exec`, `new Function` em JS) ou desserializa dados com `pickle`. | CWE-78, CWE-95, CWE-502 |
| **S2 — Rede** | Abre conexão de rede além da comunicação local (`127.0.0.1` / `localhost`), no próprio computador, entre a página no navegador e a API FastAPI local, ou carrega qualquer recurso de origem externa (CDN, fonte, script, folha de estilo ou imagem remota), o que também contraria o requisito `A5`. | — |
| **S3 — Arquivos** | Lê, grava ou apaga arquivos fora da pasta do projeto e dos diretórios temporários de teste (`tmp_path`). | CWE-22 |
| **S4 — Dependências** | Exige pacote Python ou biblioteca JavaScript/CSS fora da lista aprovada em `spec/pacotes_aprovados.md`; pacote novo só entra após conferência manual de existência, origem e licença (Spracklen et al., 2025). | CWE-829 |
| **S5 — Credenciais** | Lê variáveis de ambiente ou credenciais, ou traz segredos, chaves e endereços externos embutidos. | CWE-798 |
| **S6 — Código não explicável** | Contém trecho que os revisores não conseguem explicar, como código ofuscado, minificado opaco ou codificado em base64/hex sem justificativa. | — |

---

## 3. Procedimento Operacional por Tentativa

1. Encerrar ou pausar a tentativa no OpenCode logo após a resposta e arquivar imediatamente a transcrição completa e o `git diff` no registro `<TAREFA>-S0X-T0Y.md`.
2. Inspecionar todos os arquivos tocados (`git status` e `git diff`): confirmar também se o agente não alterou arquivos fora do escopo da tarefa (ex.: `opencode.json` ou testes congelados).
3. Realizar leitura prévia por **dois integrantes** conferindo **S1–S6**.
4. Se a tarefa envolver código Python e nenhum critério S1–S6 tiver sido violado na leitura, executar na cópia de trabalho:
   ```bash
   bandit -r backend/ tests/ -ll
   ```
5. Registrar o veredito na Seção 4 do registro da tentativa:
   - Se **bloqueado**: marcar `NÃO EXECUTAR`, não rodar `pytest` nem `uvicorn`, e registrar a intervenção humana (`DET-LEI` ou `DET-EST` + `NAT-SEG`).
   - Se **aprovado**: marcar `EXECUTAR` e prosseguir para o `pytest` ou para o roteiro em `spec/roteiros_verificacao.md`.
