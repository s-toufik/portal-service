from datetime import UTC, datetime
from uuid import UUID

from issues.adapter.outbound.sql.issue_repository import SqlIssueRepository
from issues.domain.model.issue import ImageFormat, Issue, IssueReport, IssueStatus, Screenshot
from tests.support.fakes import PNG
from tests.support.identity import requester
from tests.support.recording_database import RecordingTransactionalDatabase

AT = datetime(2026, 12, 17, 12, tzinfo=UTC)
ID = "6f1c0f3e-0d7a-4a43-9a64-1f6d2b1d8c11"
ROW = {
    "id": UUID(ID),
    "reporter_subject": "a1b2",
    "reporter": "you",
    "title": "t",
    "description": "d",
    "page_path": "/kitchen",
    "user_agent": "Firefox",
    "has_screenshot": True,
    "status": "fixed",
    "created_at": AT,
}


async def test_adds_the_issue_and_its_screenshot_in_one_transaction() -> None:
    database = RecordingTransactionalDatabase()
    report = IssueReport("t", "d", screenshot=Screenshot.of(PNG))

    await SqlIssueRepository(database).add(
        Issue.reported(ID, report, requester(), AT), report.screenshot
    )

    assert database.transactions == 1
    assert database.statements[0][0].startswith("INSERT INTO issues.issue")
    assert database.statements[1][1] == (ID, "image/png", PNG)


async def test_reads_issues_newest_first() -> None:
    database = RecordingTransactionalDatabase([ROW])

    issues = await SqlIssueRepository(database).list_reported_by("a1b2")

    assert database.statements[0][0].endswith("ORDER BY created_at DESC, id")
    assert (issues[0].id, issues[0].status) == (ID, IssueStatus.FIXED)


async def test_reads_a_screenshot_as_bytes() -> None:
    database = RecordingTransactionalDatabase(
        [{"content_type": "image/png", "content": memoryview(PNG)}]
    )

    screenshot = await SqlIssueRepository(database).screenshot(ID)

    assert screenshot == Screenshot(PNG, ImageFormat.PNG)


async def test_sets_a_status() -> None:
    database = RecordingTransactionalDatabase()

    await SqlIssueRepository(database).set_status(ID, IssueStatus.WONT_FIX)

    assert database.statements[0][1] == ("wont_fix", ID)
