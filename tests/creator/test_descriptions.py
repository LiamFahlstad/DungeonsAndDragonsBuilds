"""The text the Character Creator shows under a picked feat, item, weapon or
fighting style (builds/character_creator/ui.py, _describe_instance;
Notes/getattr-cleanup-plan.md Phase 5): one typed branch per kind, each
described against a character with nothing chosen yet."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from builds.character_creator.ui import _describe_instance  # noqa: E402
from character_content.features.class_features.barbarian.barbarian_features import (  # noqa: E402
    Rage,
)
from character_content.features.combat_features.fighting_styles import (
    Archery,
)  # noqa: E402
from character_content.features.subclass_features_2014.paladin.paladin_watchers_features import (  # noqa: E402
    WatchersWill,
)
from character_content.items.weapons.magic import Bloodletter  # noqa: E402
from character_content.items.weapons.martial_melee import Longsword  # noqa: E402
from character_content.tool_proficiencies.proficiencies import (
    ThievesTools,
)  # noqa: E402


def test_a_feature_that_reads_its_character_is_described():
    """Rage's text reads the character (its uses), which the creator passed
    as None before and so showed nothing."""
    text = _describe_instance(Rage())
    assert text is not None and text.startswith("You can imbue yourself")


def test_a_feature_needing_a_chosen_character_has_none():
    """Watcher's Will needs ability scores: Character raises MissingSource
    for the empty character, and only that is caught."""
    assert _describe_instance(WatchersWill()) is None


def test_a_weapon_shows_its_properties_and_mastery():
    assert _describe_instance(Longsword()) == (
        "Versatile (1d10): Can use one or two hands; if two-handed, use damage"
        " die shown in parentheses. Sap (mastery): On a hit, the target has"
        " Disadvantage on its next attack before your next turn starts."
    )


def test_a_magic_weapon_shows_its_own_text():
    text = _describe_instance(Bloodletter())
    assert text is not None and text.startswith("Wounds from this blade")


def test_a_fighting_style_shows_its_description():
    text = _describe_instance(Archery())
    assert text is not None and text.startswith("Archery: You gain a +2 bonus")


def test_a_kind_it_doesnt_describe_has_none():
    assert _describe_instance(ThievesTools()) is None
    assert _describe_instance(None) is None
