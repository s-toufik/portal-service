from typing import Protocol

from issues.domain.model.issue import Issue
from issues.domain.model.requester import Requester


class ListIssuesPort(Protocol):
    async def handle(self, requester: Requester) -> list[Issue]: ...
