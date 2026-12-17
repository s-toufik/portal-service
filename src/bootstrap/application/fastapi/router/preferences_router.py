from collections.abc import Callable

from fastapi import APIRouter

from bootstrap.application.fastapi.router.token_identity import CurrentOwner
from bootstrap.application.fastapi.schema.preferences_schema import (
    PreferencesChangeSchema,
    PreferencesSchema,
)
from bootstrap.constant import PREFERENCES_PATH
from preferences.application.port.inbound.change_preferences_port import ChangePreferencesPort
from preferences.application.port.inbound.get_preferences_port import GetPreferencesPort

PREFERENCES_TAG: str = "Preferences"


def preferences_router(
    get_preferences: Callable[[], GetPreferencesPort],
    change_preferences: Callable[[], ChangePreferencesPort],
) -> APIRouter:
    router = APIRouter(tags=[PREFERENCES_TAG])

    @router.get(PREFERENCES_PATH)
    async def mine(owner: CurrentOwner) -> PreferencesSchema:
        return PreferencesSchema.from_domain(await get_preferences().handle(owner))

    @router.patch(PREFERENCES_PATH)
    async def change(owner: CurrentOwner, change: PreferencesChangeSchema) -> PreferencesSchema:
        preferences = await change_preferences().handle(owner, change.to_domain())
        return PreferencesSchema.from_domain(preferences)

    return router
