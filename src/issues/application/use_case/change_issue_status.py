from issues.application.port.outbound.issue_repository_port import IssueRepository
from issues.domain.exception.issue_not_found import IssueNotFound
from issues.domain.model.issue import Issue, IssueStatus
from issues.domain.model.requester import Requester
from issues.domain.service.issue_access import IssueAccess


class ChangeIssueStatus:
    def __init__(self, repository: IssueRepository, access: IssueAccess) -> None:
        self._repository = repository
        self._access = access

    async def handle(self, requester: Requester, issue_id: str, status: IssueStatus) -> Issue:
        self._access.ensure_can_triage(requester)
        issue = await self._repository.get(issue_id)
        if issue is None:
            raise IssueNotFound(issue_id)
        triaged = issue.triaged(status)
        await self._repository.set_status(issue_id, triaged.status)
        return triaged
