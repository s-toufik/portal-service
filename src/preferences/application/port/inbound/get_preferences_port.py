from typing import Protocol

from preferences.domain.model.preferences import Preferences


class GetPreferencesPort(Protocol):
    async def handle(self, owner: str) -> Preferences: ...
