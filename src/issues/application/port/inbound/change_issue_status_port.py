from typing import Protocol

from issues.domain.model.issue import Issue, IssueStatus
from issues.domain.model.requester import Requester


class ChangeIssueStatusPort(Protocol):
    async def handle(self, requester: Requester, issue_id: str, status: IssueStatus) -> Issue: ...
