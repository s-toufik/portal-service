from dataclasses import dataclass

from pycraftcore.application_configuration.model import AsgiServer
from pycraftcore.oidc import ResourceServerSettings

from issues.domain.service.issue_access import IssueAccess


@dataclass(frozen=True, slots=True)
class ServerParameters:
    resource_server: ResourceServerSettings
    issue_access: IssueAccess

    @classmethod
    def of(cls, server: AsgiServer) -> ServerParameters:
        parameters = server.parameters
        return cls(
            resource_server=ResourceServerSettings.of(parameters["resource_server"]),
            issue_access=IssueAccess(
                required_role=str(parameters["issues_role"] or "").strip(),
                admin_group=str(parameters["admin_group"] or "").strip(),
            ),
        )
