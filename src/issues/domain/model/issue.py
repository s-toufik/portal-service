from dataclasses import dataclass, replace
from datetime import datetime
from enum import StrEnum
from typing import Final, Self

from issues.domain.exception.invalid_issue import InvalidIssue
from issues.domain.model.requester import Requester

TITLE_MAX: Final[int] = 200
DESCRIPTION_MAX: Final[int] = 4000
PAGE_PATH_MAX: Final[int] = 500
USER_AGENT_MAX: Final[int] = 500
SCREENSHOT_MAX_BYTES: Final[int] = 2 * 1024 * 1024


class IssueStatus(StrEnum):
    OPEN = "open"
    FIXED = "fixed"
    WONT_FIX = "wont_fix"


class ImageFormat(StrEnum):
    PNG = "image/png"
    JPEG = "image/jpeg"
    WEBP = "image/webp"


@dataclass(frozen=True, slots=True)
class Screenshot:
    content: bytes
    format: ImageFormat

    @classmethod
    def of(cls, content: bytes) -> Self:
        if not content:
            raise InvalidIssue("The screenshot is empty")
        if len(content) > SCREENSHOT_MAX_BYTES:
            raise InvalidIssue(f"The screenshot is over {SCREENSHOT_MAX_BYTES // (1024 * 1024)} MB")
        return cls(content, _format_of(content))


@dataclass(frozen=True, slots=True)
class IssueReport:
    title: str
    description: str
    page_path: str = ""
    user_agent: str = ""
    screenshot: Screenshot | None = None

    def __post_init__(self) -> None:
        _require_text("title", self.title, TITLE_MAX)
        _require_text("description", self.description, DESCRIPTION_MAX)
        _limit("page path", self.page_path, PAGE_PATH_MAX)
        _limit("browser", self.user_agent, USER_AGENT_MAX)


@dataclass(frozen=True, slots=True)
class Issue:
    id: str
    reporter_subject: str
    reporter: str
    title: str
    description: str
    page_path: str
    user_agent: str
    has_screenshot: bool
    status: IssueStatus
    created_at: datetime

    @classmethod
    def reported(
        cls, issue_id: str, report: IssueReport, requester: Requester, at: datetime
    ) -> Self:
        return cls(
            id=issue_id,
            reporter_subject=requester.subject,
            reporter=requester.username,
            title=report.title.strip(),
            description=report.description.strip(),
            page_path=report.page_path.strip(),
            user_agent=report.user_agent.strip(),
            has_screenshot=report.screenshot is not None,
            status=IssueStatus.OPEN,
            created_at=at,
        )

    def reported_by(self, requester: Requester) -> bool:
        return self.reporter_subject == requester.subject

    def triaged(self, status: IssueStatus) -> Issue:
        return replace(self, status=status)


def _format_of(content: bytes) -> ImageFormat:
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return ImageFormat.PNG
    if content.startswith(b"\xff\xd8\xff"):
        return ImageFormat.JPEG
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return ImageFormat.WEBP
    raise InvalidIssue("The screenshot must be a PNG, JPEG or WebP image")


def _require_text(name: str, value: str, maximum: int) -> None:
    if not value.strip():
        raise InvalidIssue(f"The {name} is required")
    _limit(name, value, maximum)


def _limit(name: str, value: str, maximum: int) -> None:
    if len(value) > maximum:
        raise InvalidIssue(f"The {name} is longer than {maximum} characters")
