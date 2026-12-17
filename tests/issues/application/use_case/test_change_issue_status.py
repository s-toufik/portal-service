from datetime import UTC, datetime

import pytest

from issues.application.use_case.change_issue_status import ChangeIssueStatus
from issues.domain.exception.issue_access_denied import IssueAccessDenied
from issues.domain.exception.issue_not_found import IssueNotFound
from issues.domain.model.issue import Issue, IssueReport, IssueStatus
from issues.domain.service.issue_access import IssueAccess
from tests.support.fakes import InMemoryIssues
from tests.support.identity import ADMIN_GROUP, ISSUES_ROLE, admin, requester

ACCESS = IssueAccess(ISSUES_ROLE, ADMIN_GROUP)


async def _repository() -> InMemoryIssues:
    repository = InMemoryIssues()
    issue = Issue.reported(
        "i1", IssueReport("t", "d"), requester(), datetime(2026, 12, 17, tzinfo=UTC)
    )
    await repository.add(issue, None)
    return repository


async def test_an_admin_marks_an_issue_fixed() -> None:
    repository = await _repository()

    issue = await ChangeIssueStatus(repository, ACCESS).handle(admin(), "i1", IssueStatus.FIXED)

    assert issue.status is IssueStatus.FIXED
    assert repository.issues["i1"].status is IssueStatus.FIXED


async def test_the_reporter_cannot_triage_their_own_issue() -> None:
    with pytest.raises(IssueAccessDenied):
        await ChangeIssueStatus(await _repository(), ACCESS).handle(
            requester(), "i1", IssueStatus.WONT_FIX
        )


async def test_a_missing_issue_is_not_found() -> None:
    with pytest.raises(IssueNotFound):
        await ChangeIssueStatus(await _repository(), ACCESS).handle(
            admin(), "missing", IssueStatus.FIXED
        )
