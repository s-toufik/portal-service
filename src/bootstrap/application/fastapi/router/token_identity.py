from typing import Annotated

from fastapi import Depends, Request
from pycraftcore.jwt import TokenClaims
from pycraftcore.web.constant import TOKEN_CLAIMS_STATE

from issues.domain.model.requester import Requester


def _claims(request: Request) -> TokenClaims:
    return getattr(request.state, TOKEN_CLAIMS_STATE)


def _owner(claims: Annotated[TokenClaims, Depends(_claims)]) -> str:
    return claims.subject


def _requester(claims: Annotated[TokenClaims, Depends(_claims)]) -> Requester:
    return Requester(claims.subject, claims.principal, claims.roles, claims.groups)


CurrentOwner = Annotated[str, Depends(_owner)]
CurrentRequester = Annotated[Requester, Depends(_requester)]
