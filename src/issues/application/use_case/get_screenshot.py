from issues.application.port.outbound.issue_repository_port import IssueRepository
from issues.domain.exception.issue_not_found import IssueNotFound
from issues.domain.exception.screenshot_not_found import ScreenshotNotFound
from issues.domain.model.issue import Screenshot
from issues.domain.model.requester import Requester
from issues.domain.service.issue_access import IssueAccess


class GetScreenshot:
    def __init__(self, repository: IssueRepository, access: IssueAccess) -> None:
        self._repository = repository
        self._access = access

    async def handle(self, requester: Requester, issue_id: str) -> Screenshot:
        issue = await self._repository.get(issue_id)
        if issue is None:
            raise IssueNotFound(issue_id)
        self._access.ensure_can_see(requester, issue)
        screenshot = await self._repository.screenshot(issue_id) if issue.has_screenshot else None
        if screenshot is None:
            raise ScreenshotNotFound(issue_id)
        return screenshot
