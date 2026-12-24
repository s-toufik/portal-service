from collections.abc import AsyncGenerator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.routing import APIRoute, iter_route_contexts
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from pycraftcore.jwt import TokenVerifier
from pycraftcore.logger.port import Logger
from pycraftcore.web.actuator import ACTUATOR_PATH, Actuator
from pycraftcore.web.middleware import BearerTokenMiddleware
from pycraftcore.web.schema import ApiSettings
from pycraftcore.web_fastapi import actuator_router, create_app, detail_handler
from starlette.middleware import Middleware

from bootstrap.application.fastapi.router.preferences_router import preferences_router
from bootstrap.constant import API_PATH
from preferences.application.port.inbound.change_preferences_port import ChangePreferencesPort
from preferences.application.port.inbound.get_preferences_port import GetPreferencesPort
from preferences.domain.exception.invalid_preference import InvalidPreference


async def _validation_detail_handler(
    _request: Request, exception: RequestValidationError
) -> Response:
    messages = [str(error["msg"]) for error in exception.errors()]
    return JSONResponse({"detail": "; ".join(messages) or "Invalid request"}, status_code=422)


def create_fastapi_api(
    api: ApiSettings,
    *,
    lifespan: Callable[[], AbstractAsyncContextManager[None]],
    get_preferences: Callable[[], GetPreferencesPort],
    change_preferences: Callable[[], ChangePreferencesPort],
    actuator: Actuator,
    verifier: TokenVerifier,
    required_role: str | None,
    logger: Logger,
) -> FastAPI:
    app: FastAPI = create_app(
        api,
        routes=[
            preferences_router(get_preferences, change_preferences),
            actuator_router(actuator),
        ],
        lifespan=lambda: _logging_routes(lifespan, app, logger),
        middleware=[
            Middleware(
                BearerTokenMiddleware,
                verifier=verifier,
                protected=[f"{api.base_path}{API_PATH}"],
                required_role=required_role,
            )
        ],
        exception_handlers={
            InvalidPreference: detail_handler(422),
            RequestValidationError: _validation_detail_handler,
        },
    )
    FastAPIInstrumentor.instrument_app(
        app, excluded_urls=ACTUATOR_PATH, exclude_spans=["receive", "send"]
    )
    return app


@asynccontextmanager
async def _logging_routes(
    lifespan: Callable[[], AbstractAsyncContextManager[None]], app: FastAPI, logger: Logger
) -> AsyncGenerator[None]:
    async with lifespan():
        for route in iter_route_contexts(app.routes):
            if isinstance(route.route, APIRoute):
                methods = " ".join(sorted(set(route.methods or ()) - {"OPTIONS", "HEAD"}))
                logger.info(f"Route {methods} {route.path} included")
        yield
