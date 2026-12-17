from dataclasses import dataclass, field

from issues.domain.exception.invalid_issue import InvalidIssue


@dataclass(frozen=True, slots=True)
class Requester:
    subject: str
    username: str
    roles: frozenset[str] = field(default_factory=frozenset)
    groups: frozenset[str] = field(default_factory=frozenset)

    def __post_init__(self) -> None:
        if not self.subject.strip() or not self.username.strip():
            raise InvalidIssue("Issues are reported by a signed-in person")
