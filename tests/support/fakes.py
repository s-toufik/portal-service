from dataclasses import replace
from datetime import datetime

from issues.domain.model.issue import Issue, IssueStatus, Screenshot
from preferences.domain.model.preferences import Preferences, PreferencesChange

PNG: bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
JPEG: bytes = b"\xff\xd8\xff\xe0" + b"\x00" * 16
WEBP: bytes = b"RIFF\x10\x00\x00\x00WEBPVP8 " + b"\x00" * 8


class InMemoryPreferences:
    def __init__(self) -> None:
        self.saved: dict[str, Preferences] = {}

    async def get(self, owner: str) -> Preferences | None:
        return self.saved.get(owner)

    async def change(self, owner: str, change: PreferencesChange, at: datetime) -> Preferences:
        current = self.saved.get(owner) or Preferences.defaults(owner)
        self.saved[owner] = current.changed(change, at)
        return self.saved[owner]


class InMemoryIssues:
    def __init__(self) -> None:
        self.issues: dict[str, Issue] = {}
        self.screenshots: dict[str, Screenshot] = {}

    async def add(self, issue: Issue, screenshot: Screenshot | None) -> None:
        self.issues[issue.id] = issue
        if screenshot is not None:
            self.screenshots[issue.id] = screenshot

    async def get(self, issue_id: str) -> Issue | None:
        return self.issues.get(issue_id)

    async def list_all(self) -> list[Issue]:
        return sorted(self.issues.values(), key=lambda issue: issue.created_at, reverse=True)

    async def list_reported_by(self, subject: str) -> list[Issue]:
        return [issue for issue in await self.list_all() if issue.reporter_subject == subject]

    async def screenshot(self, issue_id: str) -> Screenshot | None:
        return self.screenshots.get(issue_id)

    async def set_status(self, issue_id: str, status: IssueStatus) -> None:
        self.issues[issue_id] = replace(self.issues[issue_id], status=status)
