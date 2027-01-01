"""content/classes/sorcerer/sorcerer_features.py: the Sorcerer's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
from content.classes.sorcerer import metamagic_options, sorcerer_features
from engine.features.feature import RegainedOn
from rules.classes import CharacterClass


def _expand_level_ranges(steps):
    """Turn get_resource_tiles()' compressed [("Lv 1-4", "1d6"), ...] steps
    back into a per-level dict, so the underlying table can be compared
    level-by-level against a hand-transcribed PHB table."""
    result = {}
    for level_range, value in steps:
        level_range = level_range.replace("Lv ", "")
        if "-" in level_range:
            start_str, end_str = level_range.split("-")
            start, end = int(start_str), int(end_str)
        else:
            start = end = int(level_range)
        for level in range(start, end + 1):
            result[level] = value
    return result


# 2024 PHB Sorcerer "Metamagic Options Known" column, transcribed by hand.
PHB_2024_METAMAGIC_OPTIONS_KNOWN = {
    2: 2,
    3: 2,
    9: 2,
    10: 4,
    11: 4,
    16: 4,
    17: 6,
    18: 6,
    20: 6,
}

# ---------------------------------------------------------------------------
# Sorcerer (2024 PHB)
# ---------------------------------------------------------------------------


class TestFontOfMagic:
    @pytest.mark.parametrize("level", [2, 3, 5, 9, 17, 20])
    def test_sorcery_points_equal_sorcerer_level(self, make_character, level):
        character = make_character(levels={CharacterClass.SORCERER: level})
        assert sorcerer_features.FontOfMagic().number_of_uses(character) == level

    def test_regained_on_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.SORCERER: 2})
        assert (
            sorcerer_features.FontOfMagic().regained_on(character)
            == RegainedOn.LONG_REST
        )


class TestMetamagic:
    def test_options_known_progression_matches_phb_table(self, make_character):
        character = make_character(levels={CharacterClass.SORCERER: 2})
        tiles = sorcerer_features.Metamagic().get_resource_tiles(character)
        label, steps = tiles[0]
        assert label == "Metamagic Options Known"
        options_by_level = _expand_level_ranges(steps)
        for level, expected in PHB_2024_METAMAGIC_OPTIONS_KNOWN.items():
            assert options_by_level[level] == str(expected), f"Sorcerer level {level}"

    # Costs from the 2024 PHB's Metamagic Options.
    @pytest.mark.parametrize(
        "option, sorcery_points",
        [
            (metamagic_options.CarefulSpell, 1),
            (metamagic_options.DistantSpell, 1),
            (metamagic_options.EmpoweredSpell, 1),
            (metamagic_options.ExtendedSpell, 1),
            (metamagic_options.HeightenedSpell, 2),
            (metamagic_options.QuickenedSpell, 2),
            (metamagic_options.SeekingSpell, 1),
            (metamagic_options.SubtleSpell, 1),
            (metamagic_options.TransmutedSpell, 1),
            (metamagic_options.TwinnedSpell, 1),
        ],
    )
    def test_option_costs(self, option, sorcery_points):
        assert option().sorcery_points == sorcery_points


class TestInnateSorcery:
    def test_two_uses_regained_on_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.SORCERER: 1})
        feature = sorcerer_features.InnateSorcery()
        assert feature.number_of_uses(character) == 2
        assert feature.regained_on(character) == RegainedOn.LONG_REST
