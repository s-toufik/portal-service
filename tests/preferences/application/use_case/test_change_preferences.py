from datetime import UTC, datetime

from preferences.application.use_case.change_preferences import ChangePreferences
from preferences.domain.model.preferences import PreferencesChange
from tests.support.fakes import InMemoryPreferences

AT = datetime(2026, 12, 17, 12, tzinfo=UTC)


async def test_each_device_changes_its_own_field_without_losing_the_other() -> None:
    repository = InMemoryPreferences()
    change = ChangePreferences(repository, clock=lambda: AT)

    await change.handle("a1b2", PreferencesChange({"theme": "forest"}))
    saved = await change.handle("a1b2", PreferencesChange({"cast": "deepforge"}))

    assert (saved.theme, saved.cast, saved.updated_at) == ("forest", "deepforge", AT)


async def test_people_keep_their_own_preferences() -> None:
    repository = InMemoryPreferences()
    change = ChangePreferences(repository, clock=lambda: AT)

    await change.handle("a1b2", PreferencesChange({"theme": "forest"}))
    await change.handle("c3d4", PreferencesChange({"theme": "navy"}))

    assert {owner: saved.theme for owner, saved in repository.saved.items()} == {
        "a1b2": "forest",
        "c3d4": "navy",
    }
