from preferences.application.use_case.get_preferences import GetPreferences
from preferences.domain.model.preferences import Preferences
from tests.support.fakes import InMemoryPreferences


async def test_someone_who_never_chose_gets_the_defaults() -> None:
    preferences = await GetPreferences(InMemoryPreferences()).handle("a1b2")

    assert preferences == Preferences.defaults("a1b2")


async def test_someone_gets_what_they_saved() -> None:
    repository = InMemoryPreferences()
    repository.saved["a1b2"] = Preferences("a1b2", theme="lilac")

    assert (await GetPreferences(repository).handle("a1b2")).theme == "lilac"
