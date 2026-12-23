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
