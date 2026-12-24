from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from pycraftcore.web.actuator import Actuator
from pycraftcore.web.schema import ApiSettings

from bootstrap.application.fastapi.fastapi_api import create_fastapi_api
from preferences.application.use_case.change_preferences import ChangePreferences
from preferences.application.use_case.get_preferences import GetPreferences
from tests.support.fakes import InMemoryPreferences
from tests.support.identity import PORTAL_ROLE, SIGNED_IN, AcceptingTokens

AT = datetime(2026, 12, 17, 12, tzinfo=UTC)


class QuietLogger:
    def __getattr__(self, _name: str):
        return lambda *_args, **_kwargs: None


@asynccontextmanager
async def nothing() -> AsyncIterator[None]:
    yield


class Portal:
    def __init__(self) -> None:
        self.preferences = InMemoryPreferences()

    def client(self, verifier: AcceptingTokens, root_path: str = "/api/portal") -> TestClient:
        app = create_fastapi_api(
            ApiSettings(title="portal-service", root_path=root_path),
            lifespan=nothing,
            get_preferences=lambda: GetPreferences(self.preferences),
            change_preferences=lambda: ChangePreferences(self.preferences, clock=lambda: AT),
            actuator=Actuator("portal-service", "1.0.0", "test", "N/A", lambda: True),
            verifier=verifier,
            required_role=PORTAL_ROLE,
            logger=QuietLogger(),  # ty: ignore[invalid-argument-type]
        )
        return TestClient(app)


@pytest.fixture
def portal() -> Portal:
    return Portal()


@pytest.fixture
def you(portal: Portal) -> Iterator[TestClient]:
    with portal.client(AcceptingTokens()) as client:
        yield client


def test_the_api_needs_a_token_and_the_portal_role(portal: Portal, you: TestClient) -> None:
    with portal.client(AcceptingTokens(roles=frozenset({"app:other"}))) as stranger:
        refused = stranger.get("/v1/me/preferences", headers=SIGNED_IN)

    assert you.get("/v1/me/preferences").status_code == 401
    assert refused.status_code == 403
    assert you.get("/api/portal/v1/me/preferences", headers=SIGNED_IN).status_code == 200
    assert you.get("/actuator/health/liveness").status_code == 200


def test_preferences_follow_the_person_and_change_field_by_field(
    portal: Portal, you: TestClient
) -> None:
    you.patch("/v1/me/preferences", headers=SIGNED_IN, json={"theme": "forest"})
    you.patch("/v1/me/preferences", headers=SIGNED_IN, json={"auto_approve": True})

    with portal.client(AcceptingTokens()) as other_device:
        mine = other_device.get("/v1/me/preferences", headers=SIGNED_IN).json()
    with portal.client(AcceptingTokens(subject="c3d4", username="them")) as someone_else:
        theirs = someone_else.get("/v1/me/preferences", headers=SIGNED_IN).json()

    assert (mine["theme"], mine["auto_approve"], mine["updated_at"]) == (
        "forest",
        True,
        "2026-12-17T12:00:00Z",
    )
    assert (theirs["theme"], theirs["auto_approve"]) == (None, False)


def test_an_invalid_or_unknown_preference_is_refused(you: TestClient) -> None:
    invalid = you.patch("/v1/me/preferences", headers=SIGNED_IN, json={"theme": "Not An Id"})
    unknown = you.patch("/v1/me/preferences", headers=SIGNED_IN, json={"font": "serif"})

    assert (invalid.status_code, unknown.status_code) == (422, 422)
    assert "not a valid theme" in invalid.json()["detail"]
