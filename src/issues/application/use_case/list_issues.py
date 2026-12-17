from issues.application.port.outbound.issue_repository_port import IssueRepository
from issues.domain.model.issue import Issue
from issues.domain.model.requester import Requester
from issues.domain.service.issue_access import IssueAccess


class ListIssues:
    def __init__(self, repository: IssueRepository, access: IssueAccess) -> None:
        self._repository = repository
        self._access = access

    async def handle(self, requester: Requester) -> list[Issue]:
        self._access.ensure_can_use(requester)
        if self._access.sees_every_issue(requester):
            return await self._repository.list_all()
        return await self._repository.list_reported_by(requester.subject)
