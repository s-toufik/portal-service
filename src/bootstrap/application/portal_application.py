import traceback
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from pycraftcore.web.asgi import ASGIApp
from pycraftcore.web.schema import ApiSettings

from bootstrap.application.fastapi.fastapi_api import create_fastapi_api
from bootstrap.configuration.settings import ProcessSettings
from bootstrap.constant import SERVER_NAME
from bootstrap.container.portal_container import PortalContainer
from src import APPLICATION_VERSION


@asynccontextmanager
async def _lifespan(container: PortalContainer) -> AsyncGenerator[None]:
    try:
        await container.boot()
    except Exception as exception:
        container.logging.critical(
            "Portal container failed to boot:\n" + "".join(traceback.format_exception(exception))
        )
        raise

    try:
        yield
    finally:
        await container.stop()


def create_portal_application(settings: ProcessSettings | None = None) -> ASGIApp:
    process_settings = settings or ProcessSettings.for_role(SERVER_NAME)
    container = PortalContainer(process_settings)
    server = container.server

    api = ApiSettings(
        title=server.name,
        version=APPLICATION_VERSION,
        base_path=server.base_path,
        root_path=server.root_path,
        docs=server.docs,
        cors_origins=server.cors_origins,
    )
    return create_fastapi_api(
        api,
        lifespan=lambda: _lifespan(container),
        get_preferences=lambda: container.get_preferences,
        change_preferences=lambda: container.change_preferences,
        report_issue=lambda: container.report_issue,
        list_issues=lambda: container.list_issues,
        get_screenshot=lambda: container.get_screenshot,
        change_issue_status=lambda: container.change_issue_status,
        actuator=container.actuator,
        verifier=container.token_verifier,
        required_role=container.server_parameters.resource_server.required_role,
        logger=container.logging,
    )
