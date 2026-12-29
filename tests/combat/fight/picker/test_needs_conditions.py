"""Rows their user can use only while it has a condition an earlier use gave
it (CombatEffect.needs_conditions), and the concentration a later step of a
casting needs (cascade.py's concentration_on).

Expected values are the rules text's:

- Frenzy (Berserker 3): "If you use Reckless Attack while your Rage is
  active, you deal extra damage to the first target you hit on your turn".
- Relentless Rage (Barbarian 11): "If you drop to 0 Hit Points while your
  Rage is active".
- Wrath of the Sea (Circle of the Sea 3): its later sprays are made while
  the Emanation it manifests lasts.
- Vermin Protectors: "While the Emanation is active, you can take a Bonus
  Action to take both of those actions".
- Spiritual Weapon: "As a Bonus Action on your later turns, you can ...
  repeat the attack", for as long as its caster concentrates on it.
"""

import pytest

from combat.encounters.basic_stat_blocks import Tiger
from combat.fight.cascade import concentration_on
from combat.fight.effects_given import is_later_step_row
from combat.fight.new_combatant import (
    combatant_from_character,
    combatant_from_stat_block,
)
from combat.fight.picker.effect_options import effect_options
from combat.fight.picker.spell_rows import spell_options
from combat.fight.picker.trigger_rows import triggered_rows
from combat.fight.saves import EffectOption
from combat.lasting_effects.damage_firings import coming_damage_firings, drop_firings
from combat.lasting_effects.firings import TriggerRow
from combat.lasting_effects.outcomes import AttackOutcome, ComingDamage, DropOutcome
from combat.lasting_effects.triggers import outcome_firings
from combat_effects.combat_effect import CombatEffect
from combat_effects.triggers import CombatTrigger, TriggerEvent
from content.classes.barbarian.barbarian_features import RelentlessRage
from content.spells.spell_factory import SpellFactory
from rules.conditions import Condition
from tests._builds import build

BERSERKER = "Y2024_Barbarian_Berserker_YmiraSkullcrusher"
SEA_DRUID = "Y2024DruidSeaCoralTidewalkerCharacterBuilder"
VERMIN_DRUID = "Y2024DruidVerminMirelaGutterwhiskCharacterBuilder"


def _row(char: dict, name: str) -> EffectOption:
    [row] = [
        row
        for _, rows in effect_options(char, all_spells=(), standard_actions=False)
        for row in rows
        if row.name == name
    ]
    return row


def _names_fired(attacker: dict, target: dict) -> list[str]:
    hit = AttackOutcome(attacker, target, True)
    return [f.row.name for f in outcome_firings([hit], triggered_rows)[0]]


def test_frenzy_comes_with_a_hit_only_while_raging():
    ymira = combatant_from_character(build(BERSERKER))
    tiger = combatant_from_stat_block(Tiger())
    ymira["conditions"] = []
    assert "Frenzy" not in _names_fired(ymira, tiger)
    ymira["conditions"] = ["Rage"]
    assert "Frenzy" in _names_fired(ymira, tiger)


def test_the_hit_creatures_conditions_dont_count():
    ymira = combatant_from_character(build(BERSERKER))
    tiger = combatant_from_stat_block(Tiger())
    tiger["conditions"] = ["Rage"]
    assert "Frenzy" not in _names_fired(ymira, tiger)


def test_the_row_says_what_its_user_needs():
    ymira = combatant_from_character(build(BERSERKER))
    frenzy = _row(ymira, "Frenzy")
    assert frenzy.needs_conditions == ("Rage",)
    assert "Only while its user has Rage." in frenzy.note
    assert _row(ymira, "Rage").needs_conditions == ()


def test_relentless_rage_answers_a_drop_to_0_only_while_raging():
    # Ymira is below level 11, so she is given the feature.
    ymira = combatant_from_character(build(BERSERKER))
    ymira["_feature_objects"] = [*ymira["_feature_objects"], RelentlessRage()]
    drop = DropOutcome(ymira, combatant_from_stat_block(Tiger()), 13, 0)

    def names() -> list[str]:
        found, _ = drop_firings(drop, triggered_rows, maximum=45)
        return [firing.row.name for firing in found]

    ymira["conditions"] = []
    assert "Relentless Rage" not in names()
    ymira["conditions"] = ["Rage"]
    assert "Relentless Rage" in names()


def test_an_answer_to_coming_damage_needs_its_conditions_too():
    ymira = combatant_from_character(build(BERSERKER))
    row = TriggerRow(
        name="Harden",
        trigger=CombatTrigger(TriggerEvent.WOULD_TAKE_DAMAGE),
        needs_conditions=("Rage",),
    )
    coming = ComingDamage(ymira, combatant_from_stat_block(Tiger()), 5, ("Fire",))
    ymira["conditions"] = []
    assert coming_damage_firings(coming, lambda char: [row]) == ([], [])
    ymira["conditions"] = ["Rage"]
    [firing] = coming_damage_firings(coming, lambda char: [row])[0]
    assert firing.row is row


def test_the_later_spray_needs_the_emanation_the_first_comes_with():
    druid = combatant_from_character(build(SEA_DRUID))
    later = _row(druid, "Wrath of the Sea: spray (later turns)")
    assert later.needs_conditions == ("Wrath of the Sea",)
    # What manifesting it gives, by the same name.
    assert _row(druid, "Wrath of the Sea").condition == "Wrath of the Sea"
    assert _row(druid, "Wrath of the Sea: spray").needs_conditions == ()


def test_the_swarms_later_uses_need_vermin_protectors():
    druid = combatant_from_character(build(VERMIN_DRUID))
    assert _row(druid, "Vermin Protectors").condition == "Vermin Protectors"
    for later in ("Disengage and Dash", "Infectious Bites"):
        row = _row(druid, f"Vermin Protectors: {later}")
        assert row.needs_conditions == ("Vermin Protectors",)


def test_needed_conditions_are_names_and_round_trip():
    effect = CombatEffect(needs_conditions=("Rage", Condition.GRAPPLED))
    assert effect.needs_conditions == ("Rage", "Grappled")
    # Plain text, though a Condition compares equal to its name.
    assert [type(name) for name in effect.needs_conditions] == [str, str]
    assert effect.to_dict()["needs_conditions"] == ["Rage", "Grappled"]
    assert CombatEffect.from_dict(effect.to_dict()) == effect
    assert CombatEffect.from_dict({}).needs_conditions == ()  # older data


@pytest.mark.parametrize(
    "needs, problem",
    [((" ",), "condition names"), (("Rage", "Rage"), "named twice")],
)
def test_needed_conditions_are_checked(needs, problem):
    with pytest.raises(ValueError, match=problem):
        CombatEffect(needs_conditions=needs)


def test_a_later_step_is_a_spells_row_that_spends_nothing():
    rows = {o.name: o for o in spell_options(SpellFactory.create("Hex"), None)}
    assert is_later_step_row(rows["Hex: move the curse"])
    assert not is_later_step_row(rows["Hex"])
    # A feature's row that spends nothing isn't one.
    ymira = combatant_from_character(build(BERSERKER))
    assert not is_later_step_row(_row(ymira, "Frenzy"))


def test_concentration_on_is_the_named_spells_entry_while_held():
    held = {"name": "Spiritual Weapon", "concentration": True}
    grease = {"name": "Grease", "concentration": False}
    caster = {"active_spells": [grease, held]}
    assert concentration_on(caster, "Spiritual Weapon") is held
    assert concentration_on(caster, "Hex") is None
    assert concentration_on(caster, "Grease") is None  # up, but not held
    assert concentration_on({}, "Spiritual Weapon") is None
