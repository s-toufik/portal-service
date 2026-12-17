from datetime import UTC, datetime

import pytest

from issues.application.use_case.report_issue import ReportIssue
from issues.domain.exception.issue_access_denied import IssueAccessDenied
from issues.domain.model.issue import IssueReport, Screenshot
from issues.domain.service.issue_access import IssueAccess
from tests.support.fakes import PNG, InMemoryIssues
from tests.support.identity import ADMIN_GROUP, ISSUES_ROLE, PORTAL_ROLE, requester

AT = datetime(2026, 12, 17, 12, tzinfo=UTC)
ACCESS = IssueAccess(ISSUES_ROLE, ADMIN_GROUP)


async def test_a_report_is_kept_with_its_screenshot() -> None:
    repository = InMemoryIssues()
    report = ReportIssue(repository, ACCESS, clock=lambda: AT, new_id=lambda: "i1")

    issue = await report.handle(requester(), IssueReport("t", "d", screenshot=Screenshot.of(PNG)))

    assert issue.id == "i1" and issue.has_screenshot
    assert repository.issues["i1"] == issue
    assert repository.screenshots["i1"].content == PNG


async def test_someone_without_the_issues_role_cannot_report() -> None:
    report = ReportIssue(InMemoryIssues(), ACCESS)

    with pytest.raises(IssueAccessDenied):
        await report.handle(requester(roles=frozenset({PORTAL_ROLE})), IssueReport("t", "d"))
