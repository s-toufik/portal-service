from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict

from preferences.domain.model.preferences import CHOICE_NAMES, Preferences, PreferencesChange


class PreferencesSchema(BaseModel):
    theme: str | None
    cast: str | None
    center_style: str | None
    assistant_agent: str | None
    assistant_model: str | None
    auto_approve: bool
    updated_at: datetime | None

    @classmethod
    def from_domain(cls, preferences: Preferences) -> Self:
        return cls(
            theme=preferences.theme,
            cast=preferences.cast,
            center_style=preferences.center_style,
            assistant_agent=preferences.assistant_agent,
            assistant_model=preferences.assistant_model,
            auto_approve=preferences.auto_approve,
            updated_at=preferences.updated_at,
        )


class PreferencesChangeSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    theme: str | None = None
    cast: str | None = None
    center_style: str | None = None
    assistant_agent: str | None = None
    assistant_model: str | None = None
    auto_approve: bool | None = None

    def to_domain(self) -> PreferencesChange:
        sent = self.model_fields_set
        return PreferencesChange(
            choices={name: getattr(self, name) for name in CHOICE_NAMES if name in sent},
            auto_approve=bool(self.auto_approve) if "auto_approve" in sent else None,
        )
