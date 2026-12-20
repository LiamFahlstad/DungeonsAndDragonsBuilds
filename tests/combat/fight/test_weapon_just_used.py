"""Features whose use is an attack with one of their owner's weapons (Notes/
combat-effects-plan/, step 9.11, R187): `WeaponAttack(just_used=True)`, a
row per weapon that comes only after an attack with that same weapon, hit
or miss (`TriggerEvent.HIT_OR_MISS`), and `WeaponAttack(unarmed=True)`, a
row per weapon that fits and the Unarmed Strike.

Expected values come from the rules text and Talon's sheet:
- Horde Breaker (Hunter 3, 2024): "Once on each of your turns when you make
  an attack with a weapon, you can make another attack with the same weapon
  against a different creature that is within 5 feet of the original
  target, that is within the weapon's range, and that you haven't attacked
  this turn."
- Retaliation (Berserker 10, 2024): "When you take damage from a creature
  that is within 5 feet of you, you can take a Reaction to make one melee
  attack against that creature, using a weapon or an Unarmed Strike."
- Rules Glossary, Weapon Attack: "an attack roll made with a weapon"; an
  Unarmed Strike isn't one.
"""

import random
from dataclasses import replace

import pytest
from PyQt6.QtWidgets import QDialog, QMessageBox

from builds.character_builder import CharacterBuilder
from builds.examples import y2024_ranger_hunter_talon_swiftarrow as talon_build
from character_content.classes.subclasses_2024.ranger_hunter import (
    HordeBreakerChoice,
    RangerHunterLevel3,
)
from character_content.features.character_feats import origin_feats
from character_content.features.subclass_features.barbarian.barbarian_path_of_the_berserker_features import (
    Retaliation,
)
from character_content.features.subclass_features.ranger.ranger_hunter_features import (
    HordeBreaker,
)
from character_content.species import human
from combat.effects.firings import TriggerChoice, TriggerMode
from combat.effects.outcomes import AttackOutcome, DamageOutcome
from combat.effects.triggers import outcome_firings
from combat.fight.attack_rolls import parse_attack_roll
from combat.fight.picker.effect_options import effect_options
from combat.fight.picker.feature_rows import feature_options
from combat.fight.picker.trigger_rows import triggered_rows
from combat.fight.picked import picked_effect
from combat.monsters.cr_2.monsters import Ogre
from combat.fight.new_combatant import combatant_from_character
from core.definitions import Skill
from model.content.combat_effect import CombatEffect, EffectRoll, WeaponAttack
from model.content.combat_modifiers import AttackKind
from model.content.combat_triggers import CombatTrigger, TriggerAim, TriggerEvent
from tests._combat_ui import make_ui


class TalonWithHordeBreaker(CharacterBuilder):
    """Talon Swiftarrow (Hunter 3) with Horde Breaker for Hunter's Prey."""

    def __init__(self):
        starter = talon_build.get_starter_class_builder()
        levels = starter.base_class_level_features.subclass_features_by_level
        levels[3] = RangerHunterLevel3(hunters_prey=HordeBreakerChoice())
        super().__init__(
            name="Talon Swiftarrow",
            starter_class_builder=starter,
            species_builder=human.HumanSpeciesBuilder(
                origin_feat=origin_feats.Tough(),
                skill_proficiency=Skill.SLEIGHT_OF_HAND,
            ),
        )


@pytest.fixture(scope="module")
def sheet():
    return TalonWithHordeBreaker().build()


@pytest.fixture
def talon(sheet):
    return combatant_from_character(sheet)


def _weapon(char, name):
    return next(w for w in char["_weapons_objects"] if w.name == name)


# ---------------------------------------------------------------------------
# As data


def test_just_used_and_unarmed_read_back_and_are_checked(sheet):
    effect = HordeBreaker().combat_effects(sheet)[0]
    assert effect.weapon == WeaponAttack(just_used=True)
    assert effect.trigger is not None
    assert effect.trigger.event is TriggerEvent.HIT_OR_MISS
    data = effect.to_dict()
    assert data["weapon"] == {"just_used": True}
    assert data["trigger"]["event"] == "hit or miss"
    assert CombatEffect.from_dict(data) == effect
    retaliation = Retaliation().combat_effects(sheet)[0]
    assert retaliation.weapon == WeaponAttack(melee=True, unarmed=True)
    assert CombatEffect.from_dict(retaliation.to_dict()) == retaliation
    with pytest.raises(ValueError, match="Unarmed Strike"):
        WeaponAttack(unarmed=True, just_used=True)
    attack = {"roll": EffectRoll.ATTACK, "weapon": WeaponAttack(just_used=True)}
    with pytest.raises(ValueError, match="just used"):
        CombatEffect(**attack)  # no trigger
    with pytest.raises(ValueError, match="just used"):
        CombatEffect(**attack, trigger=CombatTrigger(TriggerEvent.HIT_BY))
    with pytest.raises(ValueError, match="just used"):
        CombatEffect(**attack, trigger=CombatTrigger(TriggerEvent.HIT, after="Bow"))
    for event in (TriggerEvent.HIT, TriggerEvent.MISS, TriggerEvent.HIT_OR_MISS):
        CombatEffect(**attack, trigger=CombatTrigger(event))
    # A hit-or-miss event takes an attack's gates, but not a hit's own.
    CombatTrigger(TriggerEvent.HIT_OR_MISS, attacks=AttackKind.WEAPON, after="Bow")
    with pytest.raises(ValueError, match="needs_damage"):
        CombatTrigger(TriggerEvent.HIT_OR_MISS, needs_damage=True)


# ---------------------------------------------------------------------------
# In the picker


def test_horde_breaker_is_a_row_per_weapon_after_that_weapon(talon, sheet):
    rows = feature_options(talon, HordeBreaker())
    weapons = [w for w in talon["_weapons_objects"] if not w.is_unarmed_strike]
    assert len(weapons) < len(talon["_weapons_objects"])  # no Unarmed Strike
    assert [r.weapon for r in rows] == [w.name for w in weapons]
    for row, weapon in zip(rows, weapons):
        assert row.row_name == f"Horde Breaker ({weapon.name})"
        assert row.bonus == weapon.calculate_total_attack_roll_bonus_int(sheet)
        die = weapon.get_damage_roll(sheet).value
        bonus = weapon.calculate_damage_bonus_int(sheet)
        assert row.damage == f"{die} + {bonus} {weapon.damage_type.value}"
        assert row.weapon_attack is True
        assert row.action_cost is None  # part of the attack it follows
        assert row.trigger is not None and row.trigger.after == weapon.name
        assert "The attack bonus isn't known" not in row.note
    # Each is asked as itself, counted once a turn as Horde Breaker, and only
    # after a picked attack, whose weapon is known.
    asked = [r for r in triggered_rows(talon) if r.counted_as == "Horde Breaker"]
    assert [r.name for r in asked] == [r.row_name for r in rows]
    assert all(r.picked_only and r.once_name == "Horde Breaker" for r in asked)


def test_retaliation_is_a_row_per_melee_weapon_and_the_unarmed_strike(talon, sheet):
    rows = feature_options(talon, Retaliation())
    melee = [w for w in talon["_weapons_objects"] if not w.traits.is_ranged]
    assert any(w.is_unarmed_strike for w in melee)
    assert len(melee) < len(talon["_weapons_objects"])  # the Longbow left out
    assert [r.weapon for r in rows] == [w.name for w in melee]
    for row, weapon in zip(rows, melee):
        assert row.action_cost == "Reaction"
        assert row.weapon_attack is not weapon.is_unarmed_strike
        assert row.bonus == weapon.calculate_total_attack_roll_bonus_int(sheet)


# ---------------------------------------------------------------------------
# What fires (Qt-free)


@pytest.fixture
def ogres():
    return [{"name": "Ogre", "hp": 68, "side": "enemy"}, {"name": "Ogre 2", "hp": 68}]


def _horde_breaker_firings(talon, ogre, used=(), dead=False, **attack):
    outcome = AttackOutcome(attacker=talon, target=ogre, **attack)
    found, _ = outcome_firings(
        [outcome],
        lambda char: [
            r for r in triggered_rows(char) if r.counted_as == "Horde Breaker"
        ],
        is_dead=lambda char: dead,
        used_this_turn=used,
    )
    return found


def test_asked_after_a_hit_or_a_miss_with_the_weapon_used(talon, ogres):
    for hit in (True, False):
        found = _horde_breaker_firings(
            talon,
            ogres[0],
            hit=hit,
            kind=AttackKind.WEAPON,
            row="Longbow",
            weapon="Longbow",
        )
        assert [f.row.name for f in found] == ["Horde Breaker (Longbow)"]
        assert found[0].mode is TriggerMode.ASK  # aimed at another creature
        assert found[0].row.trigger.aim is TriggerAim.ANOTHER
    # A spell's attack with the Shortsword (Booming Blade) is the Shortsword's.
    found = _horde_breaker_firings(
        talon,
        ogres[0],
        hit=True,
        kind=AttackKind.WEAPON,
        row="Booming Blade",
        weapon="Shortsword",
    )
    assert [f.row.name for f in found] == ["Horde Breaker (Shortsword)"]
    # The target the first attack dropped is where the second starts from.
    found = _horde_breaker_firings(
        talon, ogres[0], dead=True, hit=True, kind=AttackKind.WEAPON, row="Longbow"
    )
    assert [f.row.name for f in found] == ["Horde Breaker (Longbow)"]


def test_not_asked_when_it_cant_be_used(talon, ogres):
    weapon_attack = {"hit": True, "kind": AttackKind.WEAPON}
    # An attack typed in: which weapon isn't known.
    assert not _horde_breaker_firings(talon, ogres[0], **weapon_attack)
    # Its own attack, with the same weapon.
    assert not _horde_breaker_firings(
        talon, ogres[0], **weapon_attack, row="Horde Breaker", weapon="Longbow"
    )
    # Not a weapon attack.
    assert not _horde_breaker_firings(
        talon, ogres[0], hit=True, kind=AttackKind.UNARMED, row="Unarmed Strike"
    )
    # Used this turn.
    assert not _horde_breaker_firings(
        talon,
        ogres[0],
        used={("Talon Swiftarrow", "Horde Breaker")},
        **weapon_attack,
        row="Longbow",
    )


def test_retaliation_asks_a_row_per_weapon_after_damage_within_5_feet(talon, ogres):
    talon["_feature_objects"] = [*talon["_feature_objects"], Retaliation()]
    outcome = DamageOutcome(source=ogres[0], target=talon, taken=9)

    def found_at(feet):
        found, _ = outcome_firings(
            [outcome],
            triggered_rows,
            is_dead=lambda char: False,
            distance_of=lambda a, b: feet,
        )
        return [f.row.name for f in found if f.row.once_name == "Retaliation"]

    melee = [w.name for w in talon["_weapons_objects"] if not w.traits.is_ranged]
    assert found_at(5) == [f"Retaliation ({name})" for name in melee]
    assert found_at(10) == []


# ---------------------------------------------------------------------------
# In the window: Talon misses an Ogre with the Longbow, then Horde Breaker


@pytest.fixture(autouse=True)
def no_modal_dialogs(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError(f"unexpected modal dialog: {args[1:3]}")

    monkeypatch.setattr(QDialog, "exec", refuse)
    monkeypatch.setattr(QMessageBox, "warning", refuse)
    monkeypatch.setattr(QMessageBox, "question", refuse)


class Answers:
    """Stands in for the trigger pop-up: applies what it's asked, a row aimed
    at another creature on `other`."""

    def __init__(self):
        self.asked: list[list[str]] = []
        self.other: dict | None = None

    def __call__(self, firings):
        self.asked.append([f.row.name for f in firings])
        aimed = tuple(
            (f, (self.other,))
            for f in firings
            if f.row.trigger.aim is not TriggerAim.TARGET and self.other is not None
        )
        return TriggerChoice(apply=tuple(firings), aimed=aimed)


@pytest.fixture
def fight(tmp_path, monkeypatch, sheet):
    """Talon (20) against two Ogres (AC 11), on Talon's turn; every d20 a
    15, every other die a 1."""
    ui = make_ui(tmp_path, [Ogre(), Ogre()], [sheet])
    talon = next(c for c in ui.characters if c["name"] == "Talon Swiftarrow")
    first, second = [c for c in ui.characters if c is not talon]
    for char, value in ((talon, 20), (first, 10), (second, 5)):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()
    ui._select_character(talon)
    answers = Answers()
    answers.other = second
    monkeypatch.setattr(ui, "_ask_triggers", answers)
    monkeypatch.setattr(random, "randint", lambda low, high: 15 if high == 20 else low)
    return ui, talon, first, second, answers


def _shoot(ui, talon, ogre, roll: str):
    row = next(
        o for _, rows in effect_options(talon) for o in rows if o.name == "Longbow"
    )
    effect = picked_effect(row, {})
    attack = parse_attack_roll(roll)
    assert effect is not None and attack is not None
    ui._set_targets([ogre])
    ui._apply_custom_effect(replace(effect, typed_attacks={id(ogre): attack}))


def test_a_miss_then_horde_breaker_hits_the_other_ogre(fight):
    ui, talon, first, second, answers = fight
    hp_first, hp_second = first["hp"], second["hp"]
    _shoot(ui, talon, first, "3")
    asked = [name for names in answers.asked for name in names]
    assert asked[0] == "Horde Breaker (Longbow)"
    assert first["hp"] == hp_first  # the miss
    # 15 + 7 hits AC 11: the Longbow's 1d8 + 3, its die a 1.
    assert second["hp"] == hp_second - 4
    # Asked once: not again after its own attack, nor a second time this turn.
    assert asked.count("Horde Breaker (Longbow)") == 1
    _shoot(ui, talon, first, "3")
    later = [name for names in answers.asked for name in names]
    assert later.count("Horde Breaker (Longbow)") == 1
