from datetime import UTC, datetime

import pytest

from issues.application.use_case.get_screenshot import GetScreenshot
from issues.domain.exception.issue_access_denied import IssueAccessDenied
from issues.domain.exception.issue_not_found import IssueNotFound
from issues.domain.exception.screenshot_not_found import ScreenshotNotFound
from issues.domain.model.issue import Issue, IssueReport, Screenshot
from issues.domain.service.issue_access import IssueAccess
from tests.support.fakes import PNG, InMemoryIssues
from tests.support.identity import ADMIN_GROUP, ISSUES_ROLE, admin, requester

ACCESS = IssueAccess(ISSUES_ROLE, ADMIN_GROUP)
AT = datetime(2026, 12, 17, tzinfo=UTC)


async def _repository() -> InMemoryIssues:
    repository = InMemoryIssues()
    with_image = Issue.reported(
        "i1", IssueReport("t", "d", screenshot=Screenshot.of(PNG)), requester(), AT
    )
    await repository.add(with_image, Screenshot.of(PNG))
    await repository.add(Issue.reported("i2", IssueReport("t", "d"), requester(), AT), None)
    return repository


async def test_the_reporter_and_admins_read_the_screenshot() -> None:
    screenshots = GetScreenshot(await _repository(), ACCESS)

    assert (await screenshots.handle(requester(), "i1")).content == PNG
    assert (await screenshots.handle(admin(), "i1")).content == PNG


async def test_someone_else_cannot_read_it() -> None:
    with pytest.raises(IssueAccessDenied):
        await GetScreenshot(await _repository(), ACCESS).handle(requester("other"), "i1")


async def test_a_missing_issue_or_screenshot_is_not_found() -> None:
    screenshots = GetScreenshot(await _repository(), ACCESS)

    with pytest.raises(IssueNotFound):
        await screenshots.handle(requester(), "missing")
    with pytest.raises(ScreenshotNotFound):
        await screenshots.handle(requester(), "i2")
