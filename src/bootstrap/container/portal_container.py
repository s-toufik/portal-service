from functools import cached_property

from pycraftcore.application_configuration import ApplicationConfiguration
from pycraftcore.application_configuration.model import AsgiServer
from pycraftcore.jwt import TokenVerifier
from pycraftcore.logger.port import Logger
from pycraftcore.web.actuator import Actuator

from bootstrap.configuration.server_parameters import ServerParameters
from bootstrap.di.portal_di import PortalDI
from issues.adapter.outbound.sql.issue_repository import SqlIssueRepository
from issues.application.port.outbound.issue_repository_port import IssueRepository
from issues.application.use_case.change_issue_status import ChangeIssueStatus
from issues.application.use_case.get_screenshot import GetScreenshot
from issues.application.use_case.list_issues import ListIssues
from issues.application.use_case.report_issue import ReportIssue
from preferences.adapter.outbound.sql.preferences_repository import SqlPreferencesRepository
from preferences.application.port.outbound.preferences_repository_port import (
    PreferencesRepository,
)
from preferences.application.use_case.change_preferences import ChangePreferences
from preferences.application.use_case.get_preferences import GetPreferences
from src import (
    APPLICATION_AUTHORS_EMAIL,
    APPLICATION_DEPLOYMENT_ENVIRONMENT,
    APPLICATION_NAME,
    APPLICATION_VERSION,
)

NOT_BOOTED: str = "The portal container is not booted"


class PortalContainer(PortalDI):
    _preferences_repository: PreferencesRepository | None = None
    _issue_repository: IssueRepository | None = None
    _ready: bool = False

    @property
    def logging(self) -> Logger:
        return self._logging

    @property
    def application_configuration(self) -> ApplicationConfiguration:
        return self._configuration

    @property
    def server(self) -> AsgiServer:
        return self._server

    @property
    def server_parameters(self) -> ServerParameters:
        return self._server_parameters

    @property
    def token_verifier(self) -> TokenVerifier:
        return self._token_verifier

    @cached_property
    def get_preferences(self) -> GetPreferences:
        return GetPreferences(_booted(self._preferences_repository))

    @cached_property
    def change_preferences(self) -> ChangePreferences:
        return ChangePreferences(_booted(self._preferences_repository))

    @cached_property
    def report_issue(self) -> ReportIssue:
        return ReportIssue(_booted(self._issue_repository), self._server_parameters.issue_access)

    @cached_property
    def list_issues(self) -> ListIssues:
        return ListIssues(_booted(self._issue_repository), self._server_parameters.issue_access)

    @cached_property
    def get_screenshot(self) -> GetScreenshot:
        return GetScreenshot(_booted(self._issue_repository), self._server_parameters.issue_access)

    @cached_property
    def change_issue_status(self) -> ChangeIssueStatus:
        return ChangeIssueStatus(
            _booted(self._issue_repository), self._server_parameters.issue_access
        )

    @cached_property
    def actuator(self) -> Actuator:
        return Actuator(
            name=APPLICATION_NAME,
            version=APPLICATION_VERSION,
            environment=APPLICATION_DEPLOYMENT_ENVIRONMENT,
            authors=APPLICATION_AUTHORS_EMAIL,
            is_ready=lambda: self._ready,
        )

    async def boot(self) -> None:
        _ = self._telemetry_provider
        postgres = await self._postgres_repository()
        self._preferences_repository = SqlPreferencesRepository(postgres)
        self._issue_repository = SqlIssueRepository(postgres)
        await self._start_factories()
        self._ready = True
        self.logging.info("Portal service container booted")

    async def stop(self) -> None:
        self._ready = False
        await self._stop_factories()
        await self._close_identity()
        await self._shutdown_telemetry()
        self.logging.info("Portal service container shut down")


def _booted[T](value: T | None) -> T:
    if value is None:
        raise RuntimeError(NOT_BOOTED)
    return value
