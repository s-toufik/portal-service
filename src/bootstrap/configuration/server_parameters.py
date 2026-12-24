from dataclasses import dataclass

from pycraftcore.application_configuration.model import AsgiServer
from pycraftcore.oidc import ResourceServerSettings


@dataclass(frozen=True, slots=True)
class ServerParameters:
    resource_server: ResourceServerSettings

    @classmethod
    def of(cls, server: AsgiServer) -> ServerParameters:
        parameters = server.parameters
        return cls(
            resource_server=ResourceServerSettings.of(parameters["resource_server"]),
        )
