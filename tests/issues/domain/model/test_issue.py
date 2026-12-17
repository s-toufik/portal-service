from datetime import UTC, datetime

import pytest

from issues.domain.exception.invalid_issue import InvalidIssue
from issues.domain.model.issue import (
    SCREENSHOT_MAX_BYTES,
    ImageFormat,
    Issue,
    IssueReport,
    IssueStatus,
    Screenshot,
)
from tests.support.fakes import JPEG, PNG, WEBP
from tests.support.identity import requester

AT = datetime(2026, 12, 17, 12, tzinfo=UTC)


def test_a_reported_issue_is_open_and_names_its_reporter() -> None:
    report = IssueReport(" Broken link ", " The kitchen link fails ", "/kitchen", "Firefox")

    issue = Issue.reported("i1", report, requester(), AT)

    assert (issue.title, issue.description, issue.reporter) == (
        "Broken link",
        "The kitchen link fails",
        "you",
    )
    assert (issue.status, issue.has_screenshot, issue.created_at) == (IssueStatus.OPEN, False, AT)
    assert issue.reported_by(requester()) and not issue.reported_by(requester("other"))


def test_triage_changes_only_the_status() -> None:
    issue = Issue.reported("i1", IssueReport("t", "d"), requester(), AT)

    triaged = issue.triaged(IssueStatus.FIXED)

    assert triaged.status is IssueStatus.FIXED
    assert (triaged.id, triaged.title, triaged.created_at) == (issue.id, issue.title, AT)


@pytest.mark.parametrize(
    ("title", "description"),
    [("", "d"), ("t", "  "), ("t" * 201, "d"), ("t", "d" * 4001)],
)
def test_a_report_needs_a_title_and_a_description_within_limits(
    title: str, description: str
) -> None:
    with pytest.raises(InvalidIssue):
        IssueReport(title, description)


@pytest.mark.parametrize(
    ("content", "image_format"),
    [(PNG, ImageFormat.PNG), (JPEG, ImageFormat.JPEG), (WEBP, ImageFormat.WEBP)],
)
def test_a_screenshot_is_known_by_its_content(content: bytes, image_format: ImageFormat) -> None:
    assert Screenshot.of(content).format is image_format


@pytest.mark.parametrize(
    "content",
    [b"", b"<svg xmlns='http://www.w3.org/2000/svg'/>", PNG + b"\x00" * SCREENSHOT_MAX_BYTES],
)
def test_a_screenshot_must_be_a_small_raster_image(content: bytes) -> None:
    with pytest.raises(InvalidIssue):
        Screenshot.of(content)
