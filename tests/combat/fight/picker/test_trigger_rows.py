"""A triggered spell row's slots (picker/trigger_rows.py): the spell slots
and Pact Magic slots of the spell's level or higher, left and when rested.

Expected values come from the 2024 class tables: a level 3 Ranger (Hanna)
has three level 1 spell slots and none higher; a level 5 Warlock (Caelum)
has two Pact Magic slots, both of level 3. A spell can be cast with a slot
of its level or higher, and a cantrip needs none."""

from builds.characters.y2024_ranger_drakewarden_hanna import (
    Y2024RangerDrakewardenHannaCharacterBuilder as Hanna,
)
from builds.characters.y2024_warlock_archfey_caelum_bladefey import (
    Y2024WarlockArchfeyCaelumBladefeyCharacterBuilder as Caelum,
)
from combat.fight.new_combatant import combatant_from_character
from combat.fight.picker.trigger_rows import spell_row_slots, triggered_rows
from combat.fight.saves import EffectOption, OptionKind
from combat_effects.standard_action_effects import standard_action_effects
from combat.lasting_effects.firings import Uses

HANNA = Hanna().build()
CAELUM = Caelum().build()


def _spell(level: int, *, counts_uses: bool = True) -> EffectOption:
    return EffectOption(
        name="A spell",
        kind=OptionKind.SPELL,
        spell_level=level,
        counts_uses=counts_uses,
    )


def test_a_rested_caster_has_every_slot_of_the_level_left():
    hanna = combatant_from_character(HANNA)
    assert spell_row_slots(hanna, _spell(1)) == Uses(left=3, most=3)


def test_spent_slots_are_not_left():
    hanna = combatant_from_character(HANNA)
    hanna["spell_slots"][1] = 1
    assert spell_row_slots(hanna, _spell(1)) == Uses(left=1, most=3)


def test_no_slot_of_the_level_or_higher_is_none():
    hanna = combatant_from_character(HANNA)
    assert spell_row_slots(hanna, _spell(2)) is None


def test_pact_magic_slots_pay_for_a_lower_level_spell():
    caelum = combatant_from_character(CAELUM)
    assert spell_row_slots(caelum, _spell(1)) == Uses(left=2, most=2)
    assert spell_row_slots(caelum, _spell(4)) is None


def test_a_cantrip_and_a_cast_already_counted_have_none():
    hanna = combatant_from_character(HANNA)
    assert spell_row_slots(hanna, _spell(0)) is None
    assert spell_row_slots(hanna, _spell(1, counts_uses=False)) is None


def test_a_caster_whose_slots_are_not_tracked_has_none():
    # The window's "No slots tracked": nothing to count them from.
    hanna = combatant_from_character(HANNA)
    hanna["spell_slots"] = {}
    assert spell_row_slots(hanna, _spell(1)) is None


def test_a_monster_s_slots_are_not_counted():
    # A monster's stat block isn't kept, so its rested slots aren't known.
    monster = {"name": "Mage", "spell_slots": {1: 4}}
    assert spell_row_slots(monster, _spell(1)) is None


def test_ensnaring_strike_s_row_counts_slots_not_uses():
    # Its uses stay None: a spell with no slot left is still offered.
    [row] = [
        r
        for r in triggered_rows(combatant_from_character(HANNA))
        if r.name == "Ensnaring Strike"
    ]
    assert row.slots == Uses(left=3, most=3)
    assert row.uses is None


def test_no_standard_action_has_a_trigger():
    # triggered_rows leaves the standard actions out, which holds only while
    # none of them is used by a trigger.
    for effect in standard_action_effects():
        assert effect.trigger is None, effect.name
