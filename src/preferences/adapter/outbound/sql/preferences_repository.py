from datetime import datetime
from typing import Any

from pycraftcore.repository.port import AsyncTransactionalRepository

from preferences.domain.model.preferences import Preferences, PreferencesChange

TABLE: str = "preferences.person"
_COLUMNS: str = (
    "owner, theme, agent_cast, center_style, assistant_agent, assistant_model, "
    "auto_approve, updated_at"
)


class SqlPreferencesRepository:
    def __init__(self, repository: AsyncTransactionalRepository) -> None:
        self._repository = repository

    async def get(self, owner: str) -> Preferences | None:
        rows = await self._repository.execute(
            f"SELECT {_COLUMNS} FROM {TABLE} WHERE owner = %s", (owner,)
        )
        return _to_preferences(rows[0]) if rows else None

    async def change(self, owner: str, change: PreferencesChange, at: datetime) -> Preferences:
        async with self._repository.transaction() as transaction:
            await transaction.execute(
                f"INSERT INTO {TABLE} (owner) VALUES (%s) ON CONFLICT (owner) DO NOTHING",
                (owner,),
            )
            rows = await transaction.execute(
                f"SELECT {_COLUMNS} FROM {TABLE} WHERE owner = %s FOR UPDATE", (owner,)
            )
            updated = _to_preferences(rows[0]).changed(change, at)
            await transaction.execute(
                f"UPDATE {TABLE} SET theme = %s, agent_cast = %s, center_style = %s, "
                "assistant_agent = %s, assistant_model = %s, auto_approve = %s, "
                "updated_at = %s WHERE owner = %s",
                (
                    updated.theme,
                    updated.cast,
                    updated.center_style,
                    updated.assistant_agent,
                    updated.assistant_model,
                    updated.auto_approve,
                    updated.updated_at,
                    owner,
                ),
            )
            return updated


def _to_preferences(row: dict[str, Any]) -> Preferences:
    return Preferences(
        owner=row["owner"],
        theme=row["theme"],
        cast=row["agent_cast"],
        center_style=row["center_style"],
        assistant_agent=row["assistant_agent"],
        assistant_model=row["assistant_model"],
        auto_approve=bool(row["auto_approve"]),
        updated_at=row["updated_at"],
    )
