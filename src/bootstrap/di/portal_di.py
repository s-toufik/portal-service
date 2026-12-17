from functools import cached_property

import httpx
from pycraftcore.application_configuration.model import DatabaseOperation
from pycraftcore.oidc import JwksTokenVerifier
from pycraftcore.repository.adapter import PostgresRepositoryFactory, PostgresSettingsMapper
from pycraftcore.repository.port import AsyncTransactionalRepository

from bootstrap.constant import IDENTITY_TIMEOUT
from bootstrap.di.base_di import BaseDI

__all__ = ["PortalDI"]

PORTAL_OPERATION: str = "portal"


class PortalDI(BaseDI):
    async def _postgres_repository(self) -> AsyncTransactionalRepository:
        operation: DatabaseOperation = self._configuration.operation.database(PORTAL_OPERATION)
        factory = PostgresRepositoryFactory(PostgresSettingsMapper(operation)())
        self._register_repository(factory)
        return await factory.connect()

    @cached_property
    def _identity_http(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=IDENTITY_TIMEOUT)

    @cached_property
    def _token_verifier(self) -> JwksTokenVerifier:
        return JwksTokenVerifier.of(self._server_parameters.resource_server, self._identity_http)

    async def _close_identity(self) -> None:
        client: httpx.AsyncClient | None = self.__dict__.pop("_identity_http", None)
        if client is not None:
            await client.aclose()
