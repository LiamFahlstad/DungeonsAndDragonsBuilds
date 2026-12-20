"""content/classes/psion/psion_features.py: the Psion's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

from content.classes.psion import psion_features
from engine.features.feature import RegainedOn

# ---------------------------------------------------------------------------
# Psion - homebrew/UA content, no official 2024 table to check numeric
# progressions against. Only the documented (prose-stated) regain cadences
# are checked.
# ---------------------------------------------------------------------------


class TestPsionRegainCadences:
    # Psion has no CharacterClass enum member (rules/classes.py only
    # defines PSION_HIT_DIE) - it isn't wired into level_per_class at all, so
    # these regained_on() checks use a plain character; none of them read
    # class level.
    def test_psionic_power_dice_regain_on_short_or_long_rest(self, make_character):
        character = make_character()
        assert (
            psion_features.PsionicPower().regained_on(character)
            == RegainedOn.SHORT_OR_LONG_REST
        )

    def test_psionic_restoration_regains_on_long_rest(self, make_character):
        character = make_character()
        assert (
            psion_features.PsionicRestoration().regained_on(character)
            == RegainedOn.LONG_REST
        )

    def test_psionic_reserves_regains_on_initiative_roll(self, make_character):
        character = make_character()
        assert (
            psion_features.PsionicReserves().regained_on(character)
            == RegainedOn.INITIATIVE_ROLL
        )
