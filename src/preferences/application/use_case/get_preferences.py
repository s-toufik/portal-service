from preferences.application.port.outbound.preferences_repository_port import (
    PreferencesRepository,
)
from preferences.domain.model.preferences import Preferences


class GetPreferences:
    def __init__(self, repository: PreferencesRepository) -> None:
        self._repository = repository

    async def handle(self, owner: str) -> Preferences:
        return await self._repository.get(owner) or Preferences.defaults(owner)
