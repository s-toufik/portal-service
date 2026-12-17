from datetime import UTC, datetime

import pytest

from issues.domain.exception.issue_access_denied import IssueAccessDenied
from issues.domain.model.issue import Issue, IssueReport
from issues.domain.service.issue_access import IssueAccess
from tests.support.identity import ADMIN_GROUP, ISSUES_ROLE, PORTAL_ROLE, admin, requester

ACCESS = IssueAccess(ISSUES_ROLE, ADMIN_GROUP)
ISSUE = Issue.reported("i1", IssueReport("t", "d"), requester(), datetime(2026, 12, 17, tzinfo=UTC))


def test_issues_need_their_role() -> None:
    with pytest.raises(IssueAccessDenied):
        ACCESS.ensure_can_use(requester(roles=frozenset({PORTAL_ROLE})))


def test_people_see_their_own_issues_and_admins_see_every_issue() -> None:
    ACCESS.ensure_can_see(requester(), ISSUE)
    ACCESS.ensure_can_see(admin(), ISSUE)

    with pytest.raises(IssueAccessDenied):
        ACCESS.ensure_can_see(requester("someone-else"), ISSUE)


def test_only_admins_triage() -> None:
    ACCESS.ensure_can_triage(admin())

    with pytest.raises(IssueAccessDenied):
        ACCESS.ensure_can_triage(requester())


def test_access_needs_its_role_and_its_admin_group() -> None:
    with pytest.raises(ValueError):
        IssueAccess("", ADMIN_GROUP)
