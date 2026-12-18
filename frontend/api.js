/**
 * Módulo utilitário para requisições HTTP à API FastAPI local na mesma origem (Tarefa INF-UI — Bloco 0).
 *
 * Implementação manual de referência na preparação da base congelada (Stage 2),
 * seguindo `spec/contratos_api.md` e `spec/contratos_e_prompts/INF-UI.md`.
 * Utiliza apenas `fetch` nativo com caminhos relativos locais (`/api/...`), sem dependências externas.
 */

const CABECALHOS_JSON = Object.freeze({
  Accept: "application/json",
  "Content-Type": "application/json",
});

/**
 * Executa `fetch` contra a mesma origem local e padroniza falhas de rede/conexão.
 * @param {string} caminho Caminho relativo iniciando em `/api/`.
 * @param {RequestInit} opcoes Opções da requisição `fetch`.
 * @returns {Promise<Response>}
 */
async function requisitarLocal(caminho, opcoes = {}) {
  try {
    return await fetch(caminho, opcoes);
  } catch (causa) {
    const erro = new Error("Não foi possível conectar ao servidor local.");
    erro.tipo = "conexao";
    erro.causa = causa;
    throw erro;
  }
}

/**
 * Lê o corpo JSON de erro de forma resiliente, fornecendo fallback estruturado em português.
 * @param {Response} resposta
 * @param {string} resumoFallback
 * @returns {Promise<{resumo: string, erros_por_campo: Record<string, string>}>}
 */
async function lerPayloadErro(resposta, resumoFallback) {
  try {
    const payload = await resposta.json();
    const resumo =
      typeof payload?.resumo === "string" && payload.resumo.trim() !== ""
        ? payload.resumo
        : resumoFallback;
    const errosPorCampo =
      payload?.erros_por_campo && typeof payload.erros_por_campo === "object"
        ? payload.erros_por_campo
        : {};
    return { resumo, erros_por_campo: errosPorCampo };
  } catch {
    return { resumo: resumoFallback, erros_por_campo: {} };
  }
}

/**
 * Extrai o nome seguro do arquivo a partir do cabeçalho `Content-Disposition`.
 * @param {string | null} contentDisposition
 * @param {string} fallback
 * @returns {string}
 */
export function extrairNomeArquivo(contentDisposition, fallback = "rascunho_exportado") {
  if (typeof contentDisposition !== "string" || contentDisposition.trim() === "") {
    return fallback;
  }

  const matchUtf8 = contentDisposition.match(/filename\*\s*=\s*UTF-8''([^;\s]+)/i);
  if (matchUtf8 && matchUtf8[1]) {
    try {
      const decodificado = decodeURIComponent(matchUtf8[1]).trim();
      if (decodificado) {
        return decodificado.replace(/[\\/]/g, "_");
      }
    } catch {
      // Prossegue para o padrão `filename="..."`
    }
  }

  const matchSimples = contentDisposition.match(/filename\s*=\s*(?:"([^"]+)"|([^;\s]+))/i);
  const bruto = (matchSimples?.[1] || matchSimples?.[2] || "").trim();
  if (!bruto) {
    return fallback;
  }
  return bruto.replace(/[\\/]/g, "_");
}

/**
 * Consulta `GET /api/modelos` e retorna a lista de modelos disponíveis.
 * @returns {Promise<Array<{id: string, titulo: string}>>}
 */
export async function listarModelos() {
  const resposta = await requisitarLocal("/api/modelos", {
    method: "GET",
    headers: { Accept: "application/json" },
  });

  if (resposta.status === 200) {
    const dados = await resposta.json();
    return Array.isArray(dados?.modelos) ? dados.modelos : [];
  }

  const erroPayload = await lerPayloadErro(
    resposta,
    "Não foi possível carregar os modelos de comunicação.",
  );
  const erro = new Error(erroPayload.resumo);
  erro.status = resposta.status;
  erro.erro = erroPayload;
  throw erro;
}

/**
 * Envia os 6 campos do formulário para `POST /api/rascunhos/gerar`.
 * @param {Record<string, string | null>} dados
 * @returns {Promise<
 *   | {ok: true, status: 200, dados: {modelo: string, assunto: string, corpo: string, prazo_formatado: string | null}}
 *   | {ok: false, status: 422, erro: {resumo: string, erros_por_campo: Record<string, string>}}
 * >}
 */
export async function gerarRascunho(dados) {
  const resposta = await requisitarLocal("/api/rascunhos/gerar", {
    method: "POST",
    headers: CABECALHOS_JSON,
    body: JSON.stringify(dados ?? {}),
  });

  if (resposta.status === 200) {
    return {
      ok: true,
      status: 200,
      dados: await resposta.json(),
    };
  }

  if (resposta.status === 422) {
    const erroPayload = await lerPayloadErro(
      resposta,
      "Corrija os campos destacados antes de gerar o rascunho.",
    );
    return {
      ok: false,
      status: 422,
      erro: erroPayload,
    };
  }

  const erroPayload = await lerPayloadErro(
    resposta,
    "Erro interno ao gerar o rascunho no servidor local.",
  );
  const erro = new Error(erroPayload.resumo);
  erro.status = resposta.status;
  erro.erro = erroPayload;
  throw erro;
}

/**
 * Envia os 6 campos + `formato` para `POST /api/rascunhos/exportar` e obtém o `Blob` e o nome do arquivo.
 * @param {Record<string, string | null>} dadosComFormato
 * @returns {Promise<
 *   | {ok: true, status: 200, blob: Blob, nomeArquivo: string}
 *   | {ok: false, status: 422, erro: {resumo: string, erros_por_campo: Record<string, string>}}
 * >}
 */
export async function exportarRascunho(dadosComFormato) {
  const resposta = await requisitarLocal("/api/rascunhos/exportar", {
    method: "POST",
    headers: CABECALHOS_JSON,
    body: JSON.stringify(dadosComFormato ?? {}),
  });

  if (resposta.status === 200) {
    const nomeArquivo = extrairNomeArquivo(
      resposta.headers.get("Content-Disposition"),
      "rascunho_exportado",
    );
    const blob = await resposta.blob();
    return {
      ok: true,
      status: 200,
      blob,
      nomeArquivo,
    };
  }

  if (resposta.status === 422) {
    const erroPayload = await lerPayloadErro(
      resposta,
      "Corrija os dados antes de exportar o arquivo.",
    );
    return {
      ok: false,
      status: 422,
      erro: erroPayload,
    };
  }

  const erroPayload = await lerPayloadErro(
    resposta,
    "Erro interno ao exportar o arquivo no servidor local.",
  );
  const erro = new Error(erroPayload.resumo);
  erro.status = resposta.status;
  erro.erro = erroPayload;
  throw erro;
}
