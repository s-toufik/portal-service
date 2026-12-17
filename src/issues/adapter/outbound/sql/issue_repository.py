from typing import Any

from pycraftcore.repository.port import AsyncTransactionalRepository

from issues.domain.model.issue import ImageFormat, Issue, IssueStatus, Screenshot

ISSUES: str = "issues.issue"
SCREENSHOTS: str = "issues.screenshot"
_COLUMNS: str = (
    "id, reporter_subject, reporter, title, description, page_path, user_agent, "
    "has_screenshot, status, created_at"
)


class SqlIssueRepository:
    def __init__(self, repository: AsyncTransactionalRepository) -> None:
        self._repository = repository

    async def add(self, issue: Issue, screenshot: Screenshot | None) -> None:
        async with self._repository.transaction() as transaction:
            await transaction.execute(
                f"INSERT INTO {ISSUES} ({_COLUMNS}) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    issue.id,
                    issue.reporter_subject,
                    issue.reporter,
                    issue.title,
                    issue.description,
                    issue.page_path,
                    issue.user_agent,
                    issue.has_screenshot,
                    issue.status.value,
                    issue.created_at,
                ),
            )
            if screenshot is not None:
                await transaction.execute(
                    f"INSERT INTO {SCREENSHOTS} (issue_id, content_type, content) "
                    "VALUES (%s, %s, %s)",
                    (issue.id, screenshot.format.value, screenshot.content),
                )

    async def get(self, issue_id: str) -> Issue | None:
        rows = await self._repository.execute(
            f"SELECT {_COLUMNS} FROM {ISSUES} WHERE id = %s", (issue_id,)
        )
        return _to_issue(rows[0]) if rows else None

    async def list_all(self) -> list[Issue]:
        rows = await self._repository.execute(
            f"SELECT {_COLUMNS} FROM {ISSUES} ORDER BY created_at DESC, id"
        )
        return [_to_issue(row) for row in rows]

    async def list_reported_by(self, subject: str) -> list[Issue]:
        rows = await self._repository.execute(
            f"SELECT {_COLUMNS} FROM {ISSUES} WHERE reporter_subject = %s "
            "ORDER BY created_at DESC, id",
            (subject,),
        )
        return [_to_issue(row) for row in rows]

    async def screenshot(self, issue_id: str) -> Screenshot | None:
        rows = await self._repository.execute(
            f"SELECT content_type, content FROM {SCREENSHOTS} WHERE issue_id = %s", (issue_id,)
        )
        if not rows:
            return None
        return Screenshot(bytes(rows[0]["content"]), ImageFormat(rows[0]["content_type"]))

    async def set_status(self, issue_id: str, status: IssueStatus) -> None:
        await self._repository.execute(
            f"UPDATE {ISSUES} SET status = %s WHERE id = %s", (status.value, issue_id)
        )


def _to_issue(row: dict[str, Any]) -> Issue:
    return Issue(
        id=str(row["id"]),
        reporter_subject=row["reporter_subject"],
        reporter=row["reporter"],
        title=row["title"],
        description=row["description"],
        page_path=row["page_path"],
        user_agent=row["user_agent"],
        has_screenshot=bool(row["has_screenshot"]),
        status=IssueStatus(row["status"]),
        created_at=row["created_at"],
    )
