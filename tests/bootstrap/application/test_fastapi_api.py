from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from pycraftcore.web.actuator import Actuator
from pycraftcore.web.schema import ApiSettings

from bootstrap.application.fastapi.fastapi_api import create_fastapi_api
from issues.application.use_case.change_issue_status import ChangeIssueStatus
from issues.application.use_case.get_screenshot import GetScreenshot
from issues.application.use_case.list_issues import ListIssues
from issues.application.use_case.report_issue import ReportIssue
from issues.domain.service.issue_access import IssueAccess
from preferences.application.use_case.change_preferences import ChangePreferences
from preferences.application.use_case.get_preferences import GetPreferences
from tests.support.fakes import PNG, InMemoryIssues, InMemoryPreferences
from tests.support.identity import (
    ADMIN_GROUP,
    ISSUES_ROLE,
    PORTAL_ROLE,
    SIGNED_IN,
    AcceptingTokens,
)

AT = datetime(2026, 12, 17, 12, tzinfo=UTC)
ACCESS = IssueAccess(ISSUES_ROLE, ADMIN_GROUP)


class QuietLogger:
    def __getattr__(self, _name: str):
        return lambda *_args, **_kwargs: None


@asynccontextmanager
async def nothing() -> AsyncIterator[None]:
    yield


class Portal:
    def __init__(self) -> None:
        self.preferences = InMemoryPreferences()
        self.issues = InMemoryIssues()

    def client(self, verifier: AcceptingTokens, root_path: str = "/api/portal") -> TestClient:
        app = create_fastapi_api(
            ApiSettings(title="portal-service", root_path=root_path),
            lifespan=nothing,
            get_preferences=lambda: GetPreferences(self.preferences),
            change_preferences=lambda: ChangePreferences(self.preferences, clock=lambda: AT),
            report_issue=lambda: ReportIssue(self.issues, ACCESS, clock=lambda: AT),
            list_issues=lambda: ListIssues(self.issues, ACCESS),
            get_screenshot=lambda: GetScreenshot(self.issues, ACCESS),
            change_issue_status=lambda: ChangeIssueStatus(self.issues, ACCESS),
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


def test_an_issue_is_reported_with_its_screenshot_then_triaged_by_an_admin(
    portal: Portal, you: TestClient
) -> None:
    created = you.post(
        "/v1/issues",
        headers=SIGNED_IN,
        data={"title": "Broken", "description": "The page fails", "page_path": "/kitchen"},
        files={"screenshot": ("shot.png", PNG, "image/png")},
    )
    issue_id = created.json()["id"]

    image = you.get(f"/v1/issues/{issue_id}/screenshot", headers=SIGNED_IN)
    refused = you.patch(f"/v1/issues/{issue_id}", headers=SIGNED_IN, json={"status": "fixed"})
    with portal.client(AcceptingTokens("c3d4", "admin", groups=frozenset({ADMIN_GROUP}))) as admin:
        listed = admin.get("/v1/issues", headers=SIGNED_IN).json()["issues"]
        triaged = admin.patch(f"/v1/issues/{issue_id}", headers=SIGNED_IN, json={"status": "fixed"})

    assert created.status_code == 201
    assert (created.json()["status"], created.json()["has_screenshot"]) == ("open", True)
    assert (image.content, image.headers["content-type"]) == (PNG, "image/png")
    assert refused.status_code == 403
    assert [issue["reporter"] for issue in listed] == ["you"]
    assert triaged.json()["status"] == "fixed"


def test_issues_need_their_own_role(portal: Portal) -> None:
    with portal.client(AcceptingTokens(roles=frozenset({PORTAL_ROLE}))) as client:
        response = client.get("/v1/issues", headers=SIGNED_IN)

    assert response.status_code == 403


def test_a_screenshot_that_is_not_an_image_is_refused(you: TestClient) -> None:
    response = you.post(
        "/v1/issues",
        headers=SIGNED_IN,
        data={"title": "t", "description": "d"},
        files={"screenshot": ("shot.svg", b"<svg/>", "image/svg+xml")},
    )

    assert response.status_code == 422


def test_an_unknown_issue_is_not_found(you: TestClient) -> None:
    response = you.get(
        "/v1/issues/6f1c0f3e-0d7a-4a43-9a64-1f6d2b1d8c11/screenshot", headers=SIGNED_IN
    )

    assert response.status_code == 404
