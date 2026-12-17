from datetime import datetime
from typing import Self

from pydantic import BaseModel

from issues.domain.model.issue import Issue, IssueStatus


class IssueSchema(BaseModel):
    id: str
    reporter: str
    title: str
    description: str
    page_path: str
    user_agent: str
    has_screenshot: bool
    status: IssueStatus
    created_at: datetime

    @classmethod
    def from_domain(cls, issue: Issue) -> Self:
        return cls(
            id=issue.id,
            reporter=issue.reporter,
            title=issue.title,
            description=issue.description,
            page_path=issue.page_path,
            user_agent=issue.user_agent,
            has_screenshot=issue.has_screenshot,
            status=issue.status,
            created_at=issue.created_at,
        )


class IssueListSchema(BaseModel):
    issues: list[IssueSchema]

    @classmethod
    def from_domain(cls, issues: list[Issue]) -> Self:
        return cls(issues=[IssueSchema.from_domain(issue) for issue in issues])


class IssueStatusChangeSchema(BaseModel):
    status: IssueStatus
