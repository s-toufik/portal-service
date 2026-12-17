import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Final, Self

from preferences.domain.exception.invalid_preference import InvalidPreference

CHOICE_NAMES: Final[tuple[str, ...]] = (
    "theme",
    "cast",
    "center_style",
    "assistant_agent",
    "assistant_model",
)
_CHOICE: Final[re.Pattern[str]] = re.compile(r"[a-z][a-z0-9-]{0,39}")
_MODEL: Final[re.Pattern[str]] = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,127}")


@dataclass(frozen=True, slots=True)
class PreferencesChange:
    choices: Mapping[str, str | None] = field(default_factory=dict)
    auto_approve: bool | None = None

    def __post_init__(self) -> None:
        unknown = sorted(set(self.choices) - set(CHOICE_NAMES))
        if unknown:
            raise InvalidPreference(f"Unknown preferences: {', '.join(unknown)}")

    def choice(self, name: str, current: str | None) -> str | None:
        return self.choices[name] if name in self.choices else current


@dataclass(frozen=True, slots=True)
class Preferences:
    owner: str
    theme: str | None = None
    cast: str | None = None
    center_style: str | None = None
    assistant_agent: str | None = None
    assistant_model: str | None = None
    auto_approve: bool = False
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.owner.strip():
            raise InvalidPreference("Preferences belong to a signed-in person")
        for name, value in (
            ("theme", self.theme),
            ("cast", self.cast),
            ("center_style", self.center_style),
            ("assistant_agent", self.assistant_agent),
        ):
            if value is not None and not _CHOICE.fullmatch(value):
                raise InvalidPreference(f"'{value}' is not a valid {name.replace('_', ' ')}")
        if self.assistant_model is not None and not _MODEL.fullmatch(self.assistant_model):
            raise InvalidPreference(f"'{self.assistant_model}' is not a valid model name")

    @classmethod
    def defaults(cls, owner: str) -> Self:
        return cls(owner)

    def changed(self, change: PreferencesChange, at: datetime) -> Preferences:
        return Preferences(
            owner=self.owner,
            theme=change.choice("theme", self.theme),
            cast=change.choice("cast", self.cast),
            center_style=change.choice("center_style", self.center_style),
            assistant_agent=change.choice("assistant_agent", self.assistant_agent),
            assistant_model=change.choice("assistant_model", self.assistant_model),
            auto_approve=self.auto_approve if change.auto_approve is None else change.auto_approve,
            updated_at=at,
        )
