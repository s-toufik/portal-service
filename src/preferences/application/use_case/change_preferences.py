from collections.abc import Callable
from datetime import UTC, datetime

from preferences.application.port.outbound.preferences_repository_port import (
    PreferencesRepository,
)
from preferences.domain.model.preferences import Preferences, PreferencesChange


def _now() -> datetime:
    return datetime.now(UTC)


class ChangePreferences:
    def __init__(
        self, repository: PreferencesRepository, clock: Callable[[], datetime] = _now
    ) -> None:
        self._repository = repository
        self._clock = clock

    async def handle(self, owner: str, change: PreferencesChange) -> Preferences:
        return await self._repository.change(owner, change, self._clock())
