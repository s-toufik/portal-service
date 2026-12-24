from datetime import datetime

from preferences.domain.model.preferences import Preferences, PreferencesChange


class InMemoryPreferences:
    def __init__(self) -> None:
        self.saved: dict[str, Preferences] = {}

    async def get(self, owner: str) -> Preferences | None:
        return self.saved.get(owner)

    async def change(self, owner: str, change: PreferencesChange, at: datetime) -> Preferences:
        current = self.saved.get(owner) or Preferences.defaults(owner)
        self.saved[owner] = current.changed(change, at)
        return self.saved[owner]
