"""content/classes/artificer/artificer_features.py: the Artificer's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.artificer import artificer_features
from engine.features.feature import RegainedOn
from rules.classes import CharacterClass

# ---------------------------------------------------------------------------
# Artificer (2024 rules)
# ---------------------------------------------------------------------------


class TestArtificerIntelligenceScaledResources:
    """Both features' own description text says 'a number of times equal to
    your Intelligence modifier (minimum of once)'."""

    @pytest.mark.parametrize(
        "feature_cls",
        [artificer_features.TinkersMagic, artificer_features.FlashofGenius],
    )
    def test_uses_equal_int_modifier_when_positive(self, make_character, feature_cls):
        character = make_character(
            intelligence=18, levels={CharacterClass.ARTIFICER: 1}
        )  # INT mod +4
        assert feature_cls().number_of_uses(character) == 4

    @pytest.mark.parametrize(
        "feature_cls",
        [artificer_features.TinkersMagic, artificer_features.FlashofGenius],
    )
    def test_uses_regained_on_long_rest(self, make_character, feature_cls):
        character = make_character(levels={CharacterClass.ARTIFICER: 1})
        assert feature_cls().regained_on(character) == RegainedOn.LONG_REST

    def test_tinkers_magic_minimum_one_use_at_zero_modifier(self, make_character):
        character = make_character(
            intelligence=10, levels={CharacterClass.ARTIFICER: 1}
        )
        assert artificer_features.TinkersMagic().number_of_uses(character) == 1

    def test_flash_of_genius_minimum_one_use_at_negative_modifier(self, make_character):
        character = make_character(intelligence=8, levels={CharacterClass.ARTIFICER: 7})
        assert artificer_features.FlashofGenius().number_of_uses(character) == 1
