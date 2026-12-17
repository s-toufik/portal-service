import uuid
from collections.abc import Callable
from datetime import UTC, datetime

from issues.application.port.outbound.issue_repository_port import IssueRepository
from issues.domain.model.issue import Issue, IssueReport
from issues.domain.model.requester import Requester
from issues.domain.service.issue_access import IssueAccess


def _now() -> datetime:
    return datetime.now(UTC)


def _new_id() -> str:
    return str(uuid.uuid4())


class ReportIssue:
    def __init__(
        self,
        repository: IssueRepository,
        access: IssueAccess,
        clock: Callable[[], datetime] = _now,
        new_id: Callable[[], str] = _new_id,
    ) -> None:
        self._repository = repository
        self._access = access
        self._clock = clock
        self._new_id = new_id

    async def handle(self, requester: Requester, report: IssueReport) -> Issue:
        self._access.ensure_can_use(requester)
        issue = Issue.reported(self._new_id(), report, requester, self._clock())
        await self._repository.add(issue, report.screenshot)
        return issue
