from collections.abc import Callable
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, File, Form, Response, UploadFile

from bootstrap.application.fastapi.router.token_identity import CurrentRequester
from bootstrap.application.fastapi.schema.issue_schema import (
    IssueListSchema,
    IssueSchema,
    IssueStatusChangeSchema,
)
from bootstrap.constant import ISSUES_PATH
from issues.application.port.inbound.change_issue_status_port import ChangeIssueStatusPort
from issues.application.port.inbound.get_screenshot_port import GetScreenshotPort
from issues.application.port.inbound.list_issues_port import ListIssuesPort
from issues.application.port.inbound.report_issue_port import ReportIssuePort
from issues.domain.model.issue import SCREENSHOT_MAX_BYTES, IssueReport, Screenshot

ISSUE_TAG: str = "Issues"


def issue_router(
    report_issue: Callable[[], ReportIssuePort],
    list_issues: Callable[[], ListIssuesPort],
    get_screenshot: Callable[[], GetScreenshotPort],
    change_issue_status: Callable[[], ChangeIssueStatusPort],
) -> APIRouter:
    router = APIRouter(tags=[ISSUE_TAG])

    @router.get(ISSUES_PATH)
    async def visible(requester: CurrentRequester) -> IssueListSchema:
        return IssueListSchema.from_domain(await list_issues().handle(requester))

    @router.post(ISSUES_PATH, status_code=201)
    async def report(
        requester: CurrentRequester,
        title: Annotated[str, Form()],
        description: Annotated[str, Form()],
        page_path: Annotated[str, Form()] = "",
        user_agent: Annotated[str, Form()] = "",
        screenshot: Annotated[UploadFile | None, File()] = None,
    ) -> IssueSchema:
        image = (
            Screenshot.of(await screenshot.read(SCREENSHOT_MAX_BYTES + 1))
            if screenshot is not None
            else None
        )
        issue = await report_issue().handle(
            requester, IssueReport(title, description, page_path, user_agent, image)
        )
        return IssueSchema.from_domain(issue)

    @router.get(ISSUES_PATH + "/{issue_id}/screenshot")
    async def screenshot_of(requester: CurrentRequester, issue_id: UUID) -> Response:
        image = await get_screenshot().handle(requester, str(issue_id))
        return Response(
            image.content,
            media_type=image.format.value,
            headers={"Cache-Control": "private, max-age=3600", "X-Content-Type-Options": "nosniff"},
        )

    @router.patch(ISSUES_PATH + "/{issue_id}")
    async def triage(
        requester: CurrentRequester, issue_id: UUID, change: IssueStatusChangeSchema
    ) -> IssueSchema:
        issue = await change_issue_status().handle(requester, str(issue_id), change.status)
        return IssueSchema.from_domain(issue)

    return router
