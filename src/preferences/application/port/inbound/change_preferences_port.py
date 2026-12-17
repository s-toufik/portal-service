from typing import Protocol

from preferences.domain.model.preferences import Preferences, PreferencesChange


class ChangePreferencesPort(Protocol):
    async def handle(self, owner: str, change: PreferencesChange) -> Preferences: ...
