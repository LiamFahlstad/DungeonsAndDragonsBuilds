"""What a creature answers damage with before it's dealt
(Notes/combat-effects-plan/, step 9.11, R186): WOULD_TAKE_DAMAGE rows,
asked before Resistance counts, so what they give counts against the
damage that triggered them, and what they roll comes off it; the
`damage_types` gate.

Expected values come from the rules text:
- Absorb Elements (XGtE): "Reaction, which you take when you take acid,
  cold, fire, lightning, or thunder damage ... You have resistance to the
  triggering damage type until the start of your next turn."
- Stone's Endurance (Goliath, 2024): "When you take damage, you can take a
  Reaction to roll 1d12. Add your Constitution modifier to the number
  rolled and reduce the damage by that total."
- Superior Hunter's Defense (Hunter Ranger 15, 2024): "When you take
  damage, you can take a Reaction to give yourself Resistance to that
  damage and any other damage of the same type until the end of the
  current turn."
- Resistance (Rules Glossary): the damage is halved, rounded down.
- Reaction (Rules Glossary): one per round; an Incapacitated creature
  can't take one.

Clover (Curse of the Lich, a Valor Bard) is given Absorb Elements; Krag
Stormfist is a Stone Giant Goliath Monk."""

import pytest

from builds.characters.y2024_bard_valor_clover import (
    Y2024BardValorCloverCharacterBuilder as Clover,
)
from builds.characters.y2024_monk_elements_krag_stormfist import (
    Y2024MonkElementsKragStormfistCharacterBuilder as Krag,
)
from character_content.features.subclass_features.ranger.ranger_hunter_features import (
    SuperiorHuntersDefense,
)
from character_content.spells.spell_classes.level1 import AbsorbElements
from combat.effects.damage_firings import coming_damage_firings
from combat.effects.firings import TriggerChoice, TriggerMode
from combat.effects.outcomes import ComingDamage
from combat.fight.picker.trigger_rows import triggered_rows
from combat.monsters.cr_2.monsters import Ogre
from core.definitions import DamageType
from core.dice import Dice
from model.content.combat_effect import CombatEffect, TurnEdge, TurnOf
from model.content.combat_modifiers import Resistance
from model.content.combat_triggers import CombatTrigger, TriggerEvent
from tests._combat_ui import make_ui

WOULD = TriggerEvent.WOULD_TAKE_DAMAGE

# ---------------------------------------------------------------------------
# The model


def test_damage_types_round_trip_as_their_names():
    trigger = CombatTrigger(WOULD, damage_types=(DamageType.FIRE, "Cold"))
    assert trigger.damage_types == (DamageType.FIRE, DamageType.COLD)
    assert trigger.to_dict() == {"event": WOULD.value, "damage_types": ["Fire", "Cold"]}
    effect = CombatEffect(name="x", trigger=trigger)
    assert CombatEffect.from_dict(effect.to_dict()).trigger == trigger


@pytest.mark.parametrize(
    "make, problem",
    [
        (
            lambda: CombatTrigger(TriggerEvent.TAKES_DAMAGE, damage_types=("Fire",)),
            "'would take damage' only",
        ),
        (lambda: CombatTrigger(WOULD, damage_types=("Wet",)), "damage_types"),
        (lambda: CombatTrigger(WOULD, damage_types=["Fire"]), "damage_types"),
    ],
)
def test_bad_damage_types_are_refused(make, problem):
    with pytest.raises(ValueError, match=problem):
        make()


def test_damage_reduction_goes_with_would_take_damage_too():
    CombatEffect(name="x", trigger=CombatTrigger(WOULD), damage_reduction="1d12")
    with pytest.raises(ValueError, match="'hit by' or 'would take damage'"):
        CombatEffect(
            name="x",
            trigger=CombatTrigger(TriggerEvent.TAKES_DAMAGE),
            damage_reduction="1d12",
        )


def test_absorb_elements_rows_each_wait_for_their_own_type():
    rows = AbsorbElements().combat_effects()
    assert [row.trigger.damage_types for row in rows] == [
        (t,)
        for t in (
            DamageType.ACID,
            DamageType.COLD,
            DamageType.FIRE,
            DamageType.LIGHTNING,
            DamageType.THUNDER,
        )
    ]
    assert all(row.trigger.event is WOULD for row in rows)


def test_superior_hunters_defense_is_a_row_per_type_until_the_turn_ends():
    rows = SuperiorHuntersDefense().combat_effects(None)
    assert len(rows) == len(DamageType)
    fire = next(row for row in rows if row.name.endswith(": Fire"))
    (badge,) = fire.conditions
    assert badge.until == (TurnEdge.END, TurnOf.CURRENT)
    assert badge.modifiers == (Resistance((DamageType.FIRE,)),)
    assert fire.targets_self
    assert fire.trigger == CombatTrigger(WOULD, damage_types=(DamageType.FIRE,))


# ---------------------------------------------------------------------------
# Which rows fire (Qt-free)


@pytest.fixture
def party(tmp_path):
    """An Ogre, Clover (with Absorb Elements) and Krag, in a fight, on the
    Ogre's turn."""
    ui = make_ui(tmp_path, [Ogre()], [Clover().build(), Krag().build()])
    clover, krag, ogre = ui.characters
    for char, value in zip(ui.characters, (5, 3, 20)):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()
    spells = dict(clover.get("_spell_objects") or {})
    spells["Absorb Elements"] = AbsorbElements()
    clover["_spell_objects"] = spells
    ui._select_character(ogre)
    return ui, clover, krag, ogre


def _absorb(found):
    return [f for f in found if f.row.name.startswith("Absorb Elements")]


def test_fire_damage_asks_only_absorb_elements_fire(party):
    _, clover, _, ogre = party
    found, spent = coming_damage_firings(
        ComingDamage(clover, ogre, 12, ("Fire",)), triggered_rows
    )
    (firing,) = _absorb(found)
    assert spent == []
    assert firing.row.name == "Absorb Elements: Fire"
    assert firing.owner is clover and firing.target is clover
    assert firing.mode is TriggerMode.ASK  # a Reaction and a slot
    assert firing.question.startswith(
        "Ogre is about to deal Clover 12 Fire damage: use Absorb Elements: Fire?"
    )
    assert firing.prompt == "Clover: Absorb Elements: Fire (before damage)"


def test_bludgeoning_damage_asks_no_absorb_elements(party):
    _, clover, _, ogre = party
    found, _ = coming_damage_firings(
        ComingDamage(clover, ogre, 12, ("Bludgeoning",)), triggered_rows
    )
    assert _absorb(found) == []


def test_damage_of_no_type_asks_each_row_if_it_was_its_type(party):
    _, clover, _, ogre = party
    found, _ = coming_damage_firings(
        ComingDamage(clover, ogre, 12, ("",)), triggered_rows
    )
    whys = {f.row.name: f.why for f in _absorb(found)}
    assert len(whys) == 5
    assert whys["Absorb Elements: Fire"] == "if it's Fire damage"


def test_no_damage_or_no_reaction_asks_nothing(party):
    _, clover, _, ogre = party
    assert coming_damage_firings(ComingDamage(clover, ogre, 0, ()), triggered_rows) == (
        [],
        [],
    )
    clover["action_uses"] = {"Reaction": 1}
    found, _ = coming_damage_firings(
        ComingDamage(clover, ogre, 12, ("Fire",)), triggered_rows
    )
    assert _absorb(found) == []


def test_stones_endurance_answers_any_damage(party):
    _, _, krag, ogre = party
    found, _ = coming_damage_firings(
        ComingDamage(krag, ogre, 9, ("Psychic",)), triggered_rows
    )
    (firing,) = [f for f in found if f.row.name == "Stone's Endurance"]
    assert firing.target is krag
    assert "Takes 1d12" in firing.question


# ---------------------------------------------------------------------------
# The window


class Answers:
    """Stands in for the pop-up: records each question, applies them all."""

    def __init__(self):
        self.asked: list[list[str]] = []

    def __call__(self, firings):
        self.asked.append([f.question for f in firings])
        return TriggerChoice(apply=tuple(firings))


@pytest.fixture
def fight(party, monkeypatch):
    ui, clover, krag, ogre = party
    answers = Answers()
    monkeypatch.setattr(ui, "_ask_triggers", answers)
    return ui, clover, krag, ogre, answers


def _typed_damage(ui, target, damage):
    """Damage typed in the main window with no attack roll (a failed save's,
    say), one Enter."""
    ui._set_targets([target])
    ui.attack_roll_input.setText("")
    ui.damage_input.setText(damage)
    ui._apply_damage_checked()


def test_absorb_elements_halves_the_fire_that_triggered_it(fight):
    ui, clover, _, _, answers = fight
    hp, slots = clover["hp"], clover["spell_slots"][1]
    _typed_damage(ui, clover, "13 fire")
    assert len(answers.asked) == 1
    assert answers.asked[0][0].startswith("Ogre is about to deal Clover 13 Fire")
    assert "Absorb Elements" in clover["conditions"]
    assert clover["hp"] == hp - 6  # 13 halved, rounded down
    assert clover["action_uses"]["Reaction"] == 1
    assert clover["spell_slots"][1] == slots - 1


def test_the_next_fire_this_round_meets_the_resistance_and_asks_nothing(fight):
    ui, clover, _, _, answers = fight
    hp = clover["hp"]
    _typed_damage(ui, clover, "13 fire")
    _typed_damage(ui, clover, "10 fire")
    assert len(answers.asked) == 1  # the Reaction is spent
    assert clover["hp"] == hp - 6 - 5


def test_one_undo_takes_back_the_damage_and_the_casting(fight):
    ui, clover, _, _, _ = fight
    hp, slots = clover["hp"], clover["spell_slots"][1]
    _typed_damage(ui, clover, "13 fire")
    ui._undo_last()
    clover = ui._find_character_by_name("Clover")
    assert clover["hp"] == hp
    assert "Absorb Elements" not in clover["conditions"]
    assert clover["spell_slots"][1] == slots
    assert (clover.get("action_uses") or {}).get("Reaction", 0) == 0


def test_with_the_setting_off_it_is_a_turn_column_button(fight):
    from dataclasses import replace

    ui, clover, _, _, answers = fight
    ui.settings = replace(ui.settings, ask_triggers=False)
    hp = clover["hp"]
    _typed_damage(ui, clover, "13 fire")
    assert answers.asked == []
    assert clover["hp"] == hp - 13
    assert "Clover: Absorb Elements: Fire (before damage)" in [
        p.prompt for p in ui._hit_prompts
    ]


def test_stones_endurance_takes_its_roll_off_damage_with_no_attack(fight, monkeypatch):
    ui, _, krag, _, answers = fight
    monkeypatch.setattr(Dice, "roll", lambda self, *_, **__: 9)
    hp, used = krag["hp"], dict(krag.get("feature_uses_used") or {})
    _typed_damage(ui, krag, "13 psychic")
    assert len(answers.asked) == 1
    assert krag["hp"] == hp - 4  # 13 - 9
    assert krag["action_uses"]["Reaction"] == 1
    assert krag.get("feature_uses_used") != used  # a Giant Ancestry use


def test_stones_endurance_can_take_it_all(fight, monkeypatch):
    ui, _, krag, _, _ = fight
    monkeypatch.setattr(Dice, "roll", lambda self, *_, **__: 18)
    hp = krag["hp"]
    _typed_damage(ui, krag, "13 psychic")
    assert krag["hp"] == hp
