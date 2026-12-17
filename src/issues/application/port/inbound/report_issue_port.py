from typing import Protocol

from issues.domain.model.issue import Issue, IssueReport
from issues.domain.model.requester import Requester


class ReportIssuePort(Protocol):
    async def handle(self, requester: Requester, report: IssueReport) -> Issue: ...
