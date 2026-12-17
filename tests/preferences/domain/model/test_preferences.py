from datetime import UTC, datetime

import pytest

from preferences.domain.exception.invalid_preference import InvalidPreference
from preferences.domain.model.preferences import Preferences, PreferencesChange

AT = datetime(2026, 12, 17, 12, tzinfo=UTC)


def test_defaults_leave_every_choice_to_the_portal() -> None:
    preferences = Preferences.defaults("a1b2")

    assert (preferences.theme, preferences.cast, preferences.auto_approve) == (None, None, False)
    assert preferences.updated_at is None


def test_a_change_touches_only_what_it_names() -> None:
    saved = Preferences("a1b2", theme="forest", cast="deepforge", auto_approve=True)

    changed = saved.changed(PreferencesChange({"theme": "navy"}), AT)

    assert (changed.theme, changed.cast, changed.auto_approve) == ("navy", "deepforge", True)
    assert changed.updated_at == AT


def test_a_null_choice_goes_back_to_the_portal_default() -> None:
    saved = Preferences("a1b2", center_style="atlas")

    assert saved.changed(PreferencesChange({"center_style": None}), AT).center_style is None


def test_auto_approve_changes_only_when_given() -> None:
    saved = Preferences("a1b2", auto_approve=True)

    assert saved.changed(PreferencesChange(), AT).auto_approve is True
    assert saved.changed(PreferencesChange(auto_approve=False), AT).auto_approve is False


def test_model_names_keep_their_provider_and_version() -> None:
    preferences = Preferences("a1b2", assistant_model="nvidia/llama-3.3-70b:instruct")

    assert preferences.assistant_model == "nvidia/llama-3.3-70b:instruct"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("theme", "Forest"),
        ("cast", "two words"),
        ("center_style", "x" * 41),
        ("assistant_agent", "<script>"),
        ("assistant_model", " leading-space"),
    ],
)
def test_a_choice_that_is_not_an_identifier_is_refused(field: str, value: str) -> None:
    with pytest.raises(InvalidPreference):
        Preferences.defaults("a1b2").changed(PreferencesChange({field: value}), AT)


def test_an_unknown_preference_is_refused() -> None:
    with pytest.raises(InvalidPreference, match="Unknown preferences: font"):
        PreferencesChange({"font": "serif"})


def test_preferences_need_an_owner() -> None:
    with pytest.raises(InvalidPreference):
        Preferences(" ")
