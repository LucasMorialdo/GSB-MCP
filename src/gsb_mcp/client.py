import os

from dotenv import load_dotenv
from typing import Any
import httpx

load_dotenv()

class GsbApiError(Exception):
    """Erro retornado pela API GSB ou falha de comunicação HTTP."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        code: str | None = None
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code

class GsbClient():

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float = 15.0
    ) -> None:
        url = base_url or os.getenv("GSB_API_URL", "http://localhost:8080")
        self.base_url = url.rstrip("/")
        self.timeout = timeout

    async def _request(
      self,
      method: str,
      path: str,
      *,
      params: dict[str, Any] | None = None,
      json: dict[str, Any] | None = None      
    ) -> Any:
        clean_params = (
            {k: v for k, v in params.items() if v is not None}
            if params
            else None
        )

        async with httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
        ) as client:
            try:
                response = await client.request(
                    method, path, params=clean_params, json=json
                )
            except httpx.ConnectError as exc:
                raise GsbApiError(
                    f"Não foi possível se conectar à API GSB em {self.base_url}. "
                    "Verifique se a API está rodando."
                ) from exc
            except httpx.TimeoutException as exc:
                raise GsbApiError(
                    "Tempo limite excedido ao aguardar resposta da API GSB"
                ) from exc

        if response.is_error:
            detail = f"Erro HTTP {response.status_code}"
            code = None
            try:
                body = response.json()
                if isinstance(body, dict):
                    detail = body.get("detail") or body.get("title") or detail
                    code = body.get("code")
                    if "errors" in body:
                        detail = f"{detail} - Campos inválidos: {body['errors']}"
            except ValueError:
                pass
            raise GsbApiError(detail, status_code=response.status_code, code=code)

        if response.status_code == 204:
            return None

        return response.json()

    async def listar_especies(
            self,
            *,
            classe_taxonomica: str | None = None,
            estilo_vida: str | None = None,
            q: str | None = None,
            page: int = 0,
            size: int = 20
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            "/api/v1/especies",
            params={
                "classeTaxonomica": classe_taxonomica,
                "estiloVida": estilo_vida,
                "q": q,
                "page": page,
                "size": size
            },
        )

    async def criar_especie(
        self,
        *,
        nome_cientifico: str,
        genero: str,
        classe_taxonomica: str,
        estilo_vida: str,
        descricao: str | None = None,
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            "/api/v1/especies",
            json={
                "nomeCientifico": nome_cientifico,
                "genero": genero,
                "classeTaxonomica": classe_taxonomica,
                "estiloVida": estilo_vida,
                "descricao": descricao
            }
        )

    async def listar_genomas(
        self,
        *,
        especie_id: int | None = None,
        status: str | None = None,
        gc_min: float | None = None,
        gc_max: float | None = None,
        tag: str | None = None,
        q: str | None = None,
        page: int = 0,
        size: int = 20
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            "/api/v1/genomas",
            params={
                "especieId": especie_id,
                "status": status,
                "gcMin": gc_min,
                "gcMax": gc_max,
                "tag": tag,
                "q": q,
                "page": page,
                "size": size
            }
        )

    async def buscar_genoma(
        self,
        genoma_id: int
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            f"/api/v1/genomas/{genoma_id}"
        )

    async def atualizar_status_genoma(
        self,
        genoma_id: int,
        status: str
    ) -> dict[str, Any]:
        return await self._request(
            "PATCH",
            f"/api/v1/genomas/{genoma_id}/status",
            json={
                "status": status
            }
        )

    async def adicionar_tag_genoma(
        self,
        genoma_id: int,
        nome: str,
        descricao: str | None = None
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            f"/api/v1/genomas/{genoma_id}/tags",
            json={
                "nome": nome,
                "descricao": descricao
            }
        )

    async def listar_sequencias_genoma(
        self,
        genoma_id: int,
        page: int = 0,
        size: int = 20
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            f"/api/v1/genomas/{genoma_id}/sequencias",
            params={
                "page": page,
                "size": size
            }
        )

    async def criar_sequencia(
        self,
        genoma_id: int,
        *,
        identificador: str,
        sequencia_dna: str,
        cabecalho: str | None = None
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            f"/api/v1/genomas/{genoma_id}/sequencias",
            json={
                "identificador": identificador,
                "cabecalho": cabecalho,
                "sequenciaDna": sequencia_dna
            }
        )

    async def obter_fita_complementar(
        self,
        sequencia_id: int,
        para_rna: bool = False
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            f"/api/v1/sequencias/{sequencia_id}/fita-complementar",
            params={
                "paraRna": para_rna
            }
        )

    async def buscar_motivo_dna(
        self,
        sequencia_id: int,
        motivo: str
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            f"/api/v1/sequencias/{sequencia_id}/buscar-motivo",
            params={
                "motivo": motivo
            }
        )

    async def registrar_analise(
        self,
        genoma_id: int,
        *,
        ferramenta: str,
        tipo_analise: str,
        versao_ferramenta: str | None = None,
        status: str | None = None,
        janelas_investigadas: int | None = None,
        janelas_afetadas: int | None = None,
        proporcao_afetada_percent: float | None = None,
        parametros: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            f"/api/v1/genomas/{genoma_id}/analises",
            json={
                "ferramenta": ferramenta,
                "versaoFerramenta": versao_ferramenta,
                "tipoAnalise": tipo_analise,
                "status": status,
                "janelasInvestigadas": janelas_investigadas,
                "janelasAfetadas": janelas_afetadas,
                "proporcaoAfetadaPercent": proporcao_afetada_percent,
                "parametros": parametros
            }
        )

    async def comparar_analises(
        self,
        *,
        tipo_analise: str | None = None,
        ferramenta: str | None = None
    ) -> list[dict[str, Any]]:
        return await self._request(
            "GET",
            "/api/v1/analises/comparativo",
            params={
                "tipoAnalise": tipo_analise,
                "ferramenta": ferramenta
            }
        )

    async def obter_resumo_estatisticas(
        self
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            "/api/v1/estatisticas/resumo"
        )

    async def criar_genoma(
        self,
        especie_id: int,
        *,
        codigo_acesso: str,
        tamanho_bp: int,
        conteudo_gc_percent: float,
        n50bp: int | None = None,
        quantidade_contigs: int | None = None,
        ano_publicacao: int | None = None,
        fonte: str | None = None
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            "/api/v1/genomas",
            json={
                "especieId": especie_id,
                "codigoAcesso": codigo_acesso,
                "tamanhoBp": tamanho_bp,
                "conteudoGcPercent": conteudo_gc_percent,
                "n50bp": n50bp,
                "quantidadeContigs": quantidade_contigs,
                "anoPublicacao": ano_publicacao,
                "fonte": fonte
            }
        )

    async def listar_analises(
        self,
        *,
        genoma_id: int | None = None,
        ferramenta: str | None = None,
        tipo_analise: str | None = None,
        status: str | None = None,
        page: int = 0,
        size: int = 20,
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            "/api/v1/analises",
            params={
                "genomaId": genoma_id,
                "ferramenta": ferramenta,
                "tipoAnalise": tipo_analise,
                "status": status,
                "page": page,
                "size": size
            }
        )
