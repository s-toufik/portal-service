import pytest

from issues.domain.exception.invalid_issue import InvalidIssue
from issues.domain.model.requester import Requester


@pytest.mark.parametrize(("subject", "username"), [("", "you"), ("a1b2", " ")])
def test_a_requester_is_a_signed_in_person(subject: str, username: str) -> None:
    with pytest.raises(InvalidIssue):
        Requester(subject, username)
