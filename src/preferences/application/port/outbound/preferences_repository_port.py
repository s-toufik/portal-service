from datetime import datetime
from typing import Protocol

from preferences.domain.model.preferences import Preferences, PreferencesChange


class PreferencesRepository(Protocol):
    async def get(self, owner: str) -> Preferences | None: ...

    async def change(self, owner: str, change: PreferencesChange, at: datetime) -> Preferences: ...
