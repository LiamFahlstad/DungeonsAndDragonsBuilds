"""Spells whose attack is made with a weapon its caster wields (Notes/
combat-effects-plan/, step 9.11): `CombatEffect.weapon` (`WeaponAttack`),
a picker row per weapon that fits, made with that weapon's attack bonus and
damage, the spell's own damage added on a hit, and its hit a weapon attack
with that weapon, for what comes after one (Sneak Attack, the weapon's
mastery).

Expected values come from the rules text and the party's sheets:
- True Strike (2024): "you make one attack with the weapon used in the
  spell's casting. The attack uses your spellcasting ability for the attack
  and damage rolls instead of using Strength or Dexterity. If the attack
  deals damage, it can be Radiant damage or the weapon's normal damage type
  (your choice). Cantrip Upgrade. ... the attack deals extra Radiant damage
  when you reach levels 5 (1d6), 11 (2d6), and 17 (3d6)." Material: "a
  weapon with which you have proficiency".
- Green-Flame Blade and Booming Blade: "make a melee attack with it [the
  weapon used in the spell's casting] ... At 5th level, the melee attack
  deals an extra 1d8 fire [thunder] damage to the target on a hit ... 2d8
  ... 11th level ... 3d8 ... 17th level." Material: "a melee weapon".
- Rules Glossary, Weapon Attack: "an attack roll made with a weapon"; an
  Unarmed Strike isn't one (so it can't be the weapon used in the casting).
"""

import random
from dataclasses import replace

import pytest
from PyQt6.QtWidgets import QDialog, QMessageBox

from builds.characters.y2024_artificer_cartographer_obmar_stalskagg import (
    Y2024ArtificerCartographerObmarStalskaggCharacterBuilder as Obmar,
)
from builds.characters.y2024_rogue_arcane_trickster_thum_schtock import (
    Y2024RogueArcaneTricksterThumSchtockCharacterBuilder as Thum,
)
from content.spells.spell_classes.cantrips import (
    BoomingBlade,
    GreenFlameBlade,
    TrueStrike,
)
from combat.lasting_effects.active_effects import find_effect
from combat.lasting_effects.firings import TriggerChoice
from combat.fight.attack_rolls import parse_attack_roll
from combat.fight.picker.pick_ranges import pick_attack_range
from combat.fight.picker.spell_rows import spell_options
from combat.fight.picked import picked_effect
from content.monsters.cr_2.monsters import Ogre
from combat.fight.new_combatant import combatant_from_character
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.damage import DamageType
from combat_effects.combat_effect import CombatEffect, EffectRoll, WeaponAttack
from tests._combat_ui import make_ui

# ---------------------------------------------------------------------------
# As data


def test_weapon_attack_reads_back_and_is_checked():
    effect = TrueStrike().combat_effects()[0]
    assert effect.weapon == WeaponAttack(
        proficient=True, spellcasting=True, damage_type=DamageType.RADIANT
    )
    data = effect.to_dict()
    assert data["weapon"] == {
        "proficient": True,
        "spellcasting": True,
        "damage_type": "Radiant",
    }
    assert CombatEffect.from_dict(data) == effect
    # An older log has no "weapon".
    assert CombatEffect.from_dict({"roll": "attack"}).weapon is None
    with pytest.raises(ValueError, match="weapon"):
        CombatEffect.from_dict({"roll": "attack", "weapon": {"reach": 5}})
    with pytest.raises(ValueError, match="True or False"):
        WeaponAttack(melee="yes")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="'attack'"):
        CombatEffect(
            roll=EffectRoll.SAVE, save_ability=Ability.DEXTERITY, weapon=WeaponAttack()
        )
    with pytest.raises(ValueError, match="'attack'"):
        CombatEffect(roll=EffectRoll.ATTACK, attack_bonus=5, weapon=WeaponAttack())


def test_the_three_cantrips_attack_with_a_weapon():
    assert GreenFlameBlade().combat_effects()[0].weapon == WeaponAttack(melee=True)
    assert BoomingBlade().combat_effects()[0].weapon == WeaponAttack(melee=True)
    # Their later steps are no attack of their own.
    assert all(e.weapon is None for e in GreenFlameBlade().combat_effects()[1:])
    assert all(e.weapon is None for e in BoomingBlade().combat_effects()[1:])


# ---------------------------------------------------------------------------
# In the picker


@pytest.fixture(scope="module")
def thum_sheet():
    return Thum().build()


@pytest.fixture(scope="module")
def thum(thum_sheet):
    return combatant_from_character(thum_sheet)


def _weapon(char, name):
    return next(w for w in char["_weapons_objects"] if w.name == name)


def test_a_row_per_melee_weapon_with_its_bonus_and_damage(thum, thum_sheet):
    rows = spell_options(BoomingBlade(), thum)
    attacks = [r for r in rows if r.name == "Booming Blade"]
    melee = [
        w
        for w in thum["_weapons_objects"]
        if not w.traits.is_ranged and not w.is_unarmed_strike
    ]
    assert melee and len(melee) < len(thum["_weapons_objects"])  # a bow left out
    assert [r.weapon for r in attacks] == [w.name for w in melee]
    for row, weapon in zip(attacks, melee):
        assert row.row_name == f"Booming Blade ({weapon.name})"
        assert row.bonus == weapon.calculate_total_attack_roll_bonus_int(thum_sheet)
        die = weapon.get_damage_roll(thum_sheet).value
        bonus = weapon.calculate_damage_bonus_int(thum_sheet)
        assert row.damage == f"{die} + {bonus} {weapon.damage_type.value}"
        assert row.weapon_attack is True
        assert row.condition == "Booming Blade"  # its badge, on a hit
        assert row.action_cost == "Action"  # the spell's, not the Attack action's
    # The moving damage stays one row.
    assert [r.name for r in rows].count("Booming Blade: moved") == 1


@pytest.mark.parametrize(
    "level, extra",
    [(4, ""), (5, " + 1d8 Fire"), (11, " + 2d8 Fire"), (17, " + 3d8 Fire")],
)
def test_the_cantrips_extra_dice_scale_with_character_level(thum, level, extra):
    caster = {**thum, "class_levels": {"Rogue": level}}
    row = spell_options(GreenFlameBlade(), caster)[0]
    assert row.damage.endswith(f"{row.rolls[0].damage_type}{extra}")
    assert "0 Fire" not in row.damage


def test_the_leaping_fire_grows_from_the_modifier_to_dice(thum, thum_sheet):
    """ "The second creature takes fire damage equal to your spellcasting
    ability modifier ... At 5th level ... 1d8 + your spellcasting ability
    modifier ... 2d8 and 2d8 [11th] ... 3d8 and 3d8 [17th]." Thum's
    spellcasting ability is Intelligence (Arcane Trickster)."""
    intelligence = thum_sheet.get_ability_modifier(Ability.INTELLIGENCE)
    for level, dice in ((4, ""), (5, "1d8 + "), (11, "2d8 + "), (17, "3d8 + ")):
        caster = {**thum, "class_levels": {"Rogue": level}}
        fire = spell_options(GreenFlameBlade(), caster)[-1]
        assert fire.name == "Green-Flame Blade: leaping fire"
        assert fire.damage == f"{dice}{intelligence} Fire"


def test_true_strike_uses_the_spellcasting_ability():
    sheet = Obmar().build()
    obmar = combatant_from_character(sheet)
    rows = [r for r in spell_options(TrueStrike(), obmar) if r.weapon]
    intelligence = sheet.get_ability_modifier(Ability.INTELLIGENCE)
    proficiency = sheet.get_proficiency_bonus()
    by_weapon = {r.weapon: r for r in rows}
    for name, row in by_weapon.items():
        weapon = _weapon(obmar, name)
        assert weapon.is_proficient(sheet)
        magic = sum(bonus for bonus, _ in weapon.get_attack_roll_bonuses(sheet))
        assert row.bonus == intelligence + proficiency + magic
        flat = sum(bonus for bonus, _ in weapon.get_damage_roll_bonuses(sheet))
        assert row.rolls[0].dice.bonus == intelligence + flat
        own = weapon.damage_type.value
        assert f"Its {own} damage can be Radiant instead" in row.note
    # A ranged weapon is a weapon too: its row reaches as far as it does.
    ranged = [r for r in rows if _weapon(obmar, r.weapon).traits.is_ranged]
    for row in ranged:
        reach = pick_attack_range(row, obmar)
        assert reach is not None and reach.normal_ft is not None


def test_with_no_weapon_known_one_row_says_what_to_give():
    rows = spell_options(GreenFlameBlade(), None)
    first = rows[0]
    assert first.weapon == "" and first.row_name == ""
    assert first.note.startswith(
        "An attack with the melee weapon used in the casting: give its attack"
        " bonus and damage."
    )
    assert first.damage == ""  # nothing before level 5, not "0 Fire"
    assert first.weapon_attack is True  # Divine Favor's damage still comes with it


# ---------------------------------------------------------------------------
# In the window: Thum's Booming Blade with his Shortsword


@pytest.fixture(autouse=True)
def no_modal_dialogs(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError(f"unexpected modal dialog: {args[1:3]}")

    monkeypatch.setattr(QDialog, "exec", refuse)
    monkeypatch.setattr(QMessageBox, "warning", refuse)
    monkeypatch.setattr(QMessageBox, "question", refuse)


class Answers:
    """Stands in for the trigger pop-up: applies what it's asked."""

    def __init__(self):
        self.asked: list[list[str]] = []

    def __call__(self, firings):
        self.asked.append([f.row.name for f in firings])
        return TriggerChoice(apply=tuple(firings))


@pytest.fixture
def fight(tmp_path, monkeypatch):
    """Thum (20) against an Ogre (10, AC 11), on Thum's turn, every die a 1."""
    sheet = Thum().build()
    ui = make_ui(tmp_path, [Ogre()], [sheet])
    thum, ogre = ui.characters
    for char, value in zip(ui.characters, (20, 10)):
        ui._initiative_inputs[id(char)].setText(str(value))
    ui._start_combat()
    ui._select_character(thum)
    answers = Answers()
    monkeypatch.setattr(ui, "_ask_triggers", answers)
    monkeypatch.setattr(random, "randint", lambda low, high: 1)
    dice = (sheet.get_class_level(CharacterClass.ROGUE) + 1) // 2
    return ui, thum, ogre, answers, dice


def _cast(ui, thum, ogre, roll: str):
    row = next(
        r for r in spell_options(BoomingBlade(), thum) if r.weapon == "Shortsword"
    )
    effect = picked_effect(row, {})
    attack = parse_attack_roll(roll)
    assert effect is not None and attack is not None
    ui._set_targets([ogre])
    ui._apply_custom_effect(replace(effect, typed_attacks={id(ogre): attack}))


def test_a_hit_is_a_shortsword_hit_for_sneak_attack_and_vex(fight):
    ui, thum, ogre, answers, dice = fight
    hp = ogre["hp"]
    _cast(ui, thum, ogre, "18")
    asked = [name for names in answers.asked for name in names]
    assert "Sneak Attack" in asked  # a weapon attack
    # The Shortsword's mastery follows it: Vex is given without asking.
    assert "Vex" in ogre["conditions"]
    # 1d6 + 3 Piercing, every die a 1, and Sneak Attack's dice of the
    # Shortsword's type.
    assert ogre["hp"] == hp - 4 - dice
    assert find_effect(ogre, "Booming Blade") is not None


def test_a_miss_gives_no_badge(fight):
    ui, thum, ogre, answers, _ = fight
    _cast(ui, thum, ogre, "2")
    assert find_effect(ogre, "Booming Blade") is None
    assert "Vex" not in ogre["conditions"]
    assert not [n for names in answers.asked for n in names if n == "Sneak Attack"]
