from dataclasses import dataclass

from issues.domain.exception.issue_access_denied import IssueAccessDenied
from issues.domain.model.issue import Issue
from issues.domain.model.requester import Requester


@dataclass(frozen=True, slots=True)
class IssueAccess:
    required_role: str
    admin_group: str

    def __post_init__(self) -> None:
        if not self.required_role.strip() or not self.admin_group.strip():
            raise ValueError("Issue access needs the role that uses issues and the admin group")

    def ensure_can_use(self, requester: Requester) -> None:
        if self.required_role not in requester.roles:
            raise IssueAccessDenied(f"The role {self.required_role} is required")

    def sees_every_issue(self, requester: Requester) -> bool:
        return self.admin_group in requester.groups

    def ensure_can_see(self, requester: Requester, issue: Issue) -> None:
        self.ensure_can_use(requester)
        if not (self.sees_every_issue(requester) or issue.reported_by(requester)):
            raise IssueAccessDenied("This issue belongs to someone else")

    def ensure_can_triage(self, requester: Requester) -> None:
        self.ensure_can_use(requester)
        if not self.sees_every_issue(requester):
            raise IssueAccessDenied(f"Only {self.admin_group} triage issues")
