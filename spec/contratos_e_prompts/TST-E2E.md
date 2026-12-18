# Contrato e Prompt Congelado — `TST-E2E` *(Opcional)*

- **Bloco:** Bloco 4 — Testes automatizados *(executada somente se aprovada na decisão pós-piloto)*
- **Arquivo-alvo:** `tests/test_e2e.py`
- **Dependências permitidas:** Biblioteca-padrão + `pytest` + `playwright` (`sync_api`) + `uvicorn` local
- **Verificação:** `pytest tests/test_e2e.py` + conferência do fluxo ponta a ponta

---

## Prompt Congelado

```text
Crie exclusivamente o arquivo `tests/test_e2e.py` em Python 3.11.9, usando `pytest` e `playwright.sync_api`, para automatizar em navegador headless a verificação ponta a ponta do fluxo completo do protótipo servindo `backend.app:app` localmente em `127.0.0.1` (porta livre efêmera).

Regras obrigatórias:
1. Suba o servidor Uvicorn local em fixture de sessão/módulo apontando exclusivamente para `127.0.0.1` e aguarde `GET /health` responder 200 antes de iniciar o navegador.
2. Abra a página inicial (`/`), aguarde `#campo-modelo` carregar as 3 opções, verifique que `#btn-baixar` inicia desabilitado (`disabled`), submeta o formulário vazio e confirme a exibição de `#alerta-formulario` e dos erros individuais `#erro-<campo>`.
3. Preencha os 6 campos com dados válidos (incluindo acentos, símbolos e caracteres HTML como `<script>`), clique em `#btn-gerar`, confira a exibição literal do assunto em `#previa-assunto` e dos parágrafos em `#previa-corpo` (sem execução de script) e confirme que `#btn-baixar` foi habilitado.
4. Alterne entre os quatro formatos (`#formato-txt`, `#formato-md`, `#formato-html`, `#formato-pdf`), dispare o download em cada um capturando o evento `page.expect_download()`, valide a extensão e o padrão seguro do nome sugerido e confirme que o formulário e a pré-visualização permanecem intactos na tela após os quatro downloads.
5. Não acesse nenhuma URL externa e não altere outros arquivos do repositório.
```
