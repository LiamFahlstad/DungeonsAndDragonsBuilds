"""content/classes/warlock/warlock_features.py: the Warlock's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

import pytest
import attr
import content.classes.warlock.warlock as WarlockBase
from content.classes.warlock import warlock_features
from engine.features.feature import RegainedOn
from rules.classes import CharacterClass

# ---------------------------------------------------------------------------
# Warlock (2024 PHB): regain cadences, and the Invocations Known table below.
# ---------------------------------------------------------------------------


class TestWarlockRegainCadences:
    def test_pact_magic_slots_regain_on_short_or_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.WARLOCK: 1})
        assert (
            warlock_features.RegainingSpellSlots().regained_on(character)
            == RegainedOn.SHORT_OR_LONG_REST
        )

    def test_magical_cunning_regains_on_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.WARLOCK: 2})
        assert (
            warlock_features.MagicalCunning().regained_on(character)
            == RegainedOn.LONG_REST
        )

    def test_mystic_arcanum_regains_on_long_rest(self, make_character):
        character = make_character(levels={CharacterClass.WARLOCK: 11})
        assert (
            warlock_features.MysticArcanum().regained_on(character)
            == RegainedOn.LONG_REST
        )


# ---------------------------------------------------------------------------
# Warlock "Invocations Known" cumulative count, 2024 PHB.
# ---------------------------------------------------------------------------

# 2024 PHB Warlock class table, "Invocations Known" column, transcribed by hand.
PHB_2024_WARLOCK_INVOCATIONS_KNOWN = {
    1: 1,
    2: 3,
    3: 3,
    4: 3,
    5: 5,
    6: 5,
    7: 6,
    8: 6,
    9: 7,
    10: 7,
    11: 7,
    12: 8,
    13: 8,
    14: 8,
    15: 9,
    16: 9,
    17: 9,
    18: 10,
    19: 10,
    20: 10,
}


def _invocation_slots_granted_at_level(level: int) -> int:
    """Count how many invocation-typed fields WarlockLevel<level> actually
    grants, by inspecting the real attr.dataclass fields (not by
    reimplementing the PHB table)."""
    cls = getattr(WarlockBase, f"WarlockLevel{level}")
    fields = attr.fields(cls)
    return sum(1 for f in fields if f.type and "Invocation" in str(f.type))


class TestWarlockInvocationsKnown:
    @pytest.mark.parametrize("level", range(1, 21))
    def test_cumulative_invocations_known(self, level):
        granted_by_level = {
            lvl: _invocation_slots_granted_at_level(lvl) for lvl in range(1, level + 1)
        }
        cumulative = sum(granted_by_level.values())
        assert cumulative == PHB_2024_WARLOCK_INVOCATIONS_KNOWN[level]
