from datetime import UTC, datetime

from pycraftcore.jwt import InvalidTokenException, TokenClaims

from issues.domain.model.requester import Requester

TOKEN: str = "test"
SIGNED_IN: dict[str, str] = {"Authorization": f"Bearer {TOKEN}"}
PORTAL_ROLE: str = "app:portal"
ISSUES_ROLE: str = "app:issues"
ADMIN_GROUP: str = "homelab-admins"


def requester(
    subject: str = "a1b2",
    username: str = "you",
    roles: frozenset[str] = frozenset({PORTAL_ROLE, ISSUES_ROLE}),
    groups: frozenset[str] = frozenset(),
) -> Requester:
    return Requester(subject, username, roles, groups)


def admin() -> Requester:
    return requester("c3d4", "admin", groups=frozenset({ADMIN_GROUP}))


class AcceptingTokens:
    def __init__(
        self,
        subject: str = "a1b2",
        username: str = "you",
        roles: frozenset[str] = frozenset({PORTAL_ROLE, ISSUES_ROLE}),
        groups: frozenset[str] = frozenset(),
    ) -> None:
        self._claims = TokenClaims(
            subject=subject,
            issued_at=datetime.now(UTC),
            username=username,
            roles=roles,
            groups=groups,
        )

    async def verify(self, token: str) -> TokenClaims:
        if token != TOKEN:
            raise InvalidTokenException("the token is not valid")
        return self._claims
