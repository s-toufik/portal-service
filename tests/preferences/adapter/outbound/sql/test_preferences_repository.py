from datetime import UTC, datetime

from preferences.adapter.outbound.sql.preferences_repository import SqlPreferencesRepository
from preferences.domain.model.preferences import PreferencesChange
from tests.support.recording_database import RecordingTransactionalDatabase

AT = datetime(2026, 12, 17, 12, tzinfo=UTC)
ROW = {
    "owner": "a1b2",
    "theme": "forest",
    "agent_cast": None,
    "center_style": "atlas",
    "assistant_agent": "kitchen",
    "assistant_model": "m",
    "auto_approve": False,
    "updated_at": AT,
}


async def test_reads_nothing_for_someone_who_never_saved() -> None:
    database = RecordingTransactionalDatabase()

    assert await SqlPreferencesRepository(database).get("a1b2") is None
    assert database.statements[0][1] == ("a1b2",)


async def test_reads_the_saved_row() -> None:
    database = RecordingTransactionalDatabase([ROW])

    preferences = await SqlPreferencesRepository(database).get("a1b2")

    assert preferences is not None
    assert (preferences.theme, preferences.center_style) == ("forest", "atlas")


async def test_a_change_locks_the_row_then_writes_it_back_in_one_transaction() -> None:
    database = RecordingTransactionalDatabase([], [ROW], [])

    saved = await SqlPreferencesRepository(database).change(
        "a1b2", PreferencesChange({"cast": "deepforge"}, auto_approve=True), AT
    )

    queries = [query for query, _ in database.statements]
    assert database.transactions == 1
    assert queries[0].startswith("INSERT INTO preferences.person (owner)")
    assert queries[1].endswith("FOR UPDATE")
    assert queries[2].startswith("UPDATE preferences.person SET")
    assert database.statements[2][1] == (
        "forest",
        "deepforge",
        "atlas",
        "kitchen",
        "m",
        True,
        AT,
        "a1b2",
    )
    assert (saved.theme, saved.cast, saved.auto_approve) == ("forest", "deepforge", True)
