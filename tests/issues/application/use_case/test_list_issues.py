from datetime import UTC, datetime

from issues.application.use_case.list_issues import ListIssues
from issues.domain.model.issue import Issue, IssueReport
from issues.domain.service.issue_access import IssueAccess
from tests.support.fakes import InMemoryIssues
from tests.support.identity import ADMIN_GROUP, ISSUES_ROLE, admin, requester


def _repository() -> InMemoryIssues:
    repository = InMemoryIssues()
    for index, person in enumerate([requester(), requester("other", "them")]):
        issue = Issue.reported(
            f"i{index}", IssueReport("t", "d"), person, datetime(2026, 12, index + 1, tzinfo=UTC)
        )
        repository.issues[issue.id] = issue
    return repository


async def test_people_list_their_own_issues() -> None:
    issues = await ListIssues(_repository(), IssueAccess(ISSUES_ROLE, ADMIN_GROUP)).handle(
        requester()
    )

    assert [issue.id for issue in issues] == ["i0"]


async def test_admins_list_every_issue_newest_first() -> None:
    issues = await ListIssues(_repository(), IssueAccess(ISSUES_ROLE, ADMIN_GROUP)).handle(admin())

    assert [issue.id for issue in issues] == ["i1", "i0"]
