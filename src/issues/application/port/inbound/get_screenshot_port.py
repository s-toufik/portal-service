from typing import Protocol

from issues.domain.model.issue import Screenshot
from issues.domain.model.requester import Requester


class GetScreenshotPort(Protocol):
    async def handle(self, requester: Requester, issue_id: str) -> Screenshot: ...
