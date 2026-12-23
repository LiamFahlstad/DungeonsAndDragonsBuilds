"""Spell.summons: a spell summons nothing unless its class overrides
summons() (content/spells/spell_summons.py has the factories;
Notes/active/summon-framework-plan.md, S4.2, and Notes/done/spell-identity-plan.md,
step 2)."""

from functools import cache

import pytest

from combat_effects.combat_effect import CombatEffect
from content.spells.spell_factory import ClassSpell, SpellFactory
from rules.abilities import Ability
from engine.spells.spell import Spell
from engine.spells.summons import (
    SummonContext,
    SummonLifetime,
    SummonSpec,
    WhenFull,
)
from rules.damage import DamageType
from rules.dice import Dice
from engine.character.view import CharacterView
from engine.creatures.combatants import ExtendedCombatantData
from engine.creatures.monster_abilities.base import MonsterAbility
from tests._builds import build

# Any build will do: these tests never build a stat block.
WILDFIRE_BUILD = "Y2014DruidWildfireEmberAshgroveCharacterBuilder"


@cache
def _sheet():
    return build(WILDFIRE_BUILD)


def _never_built(character: CharacterView, ctx: SummonContext):
    raise AssertionError("the stat block isn't built in these tests")


def test_a_spell_without_an_override_summons_nothing():
    fireball = SpellFactory.create("Fireball", Ability.INTELLIGENCE)
    assert fireball.summons(_sheet(), 3) == []


def test_an_override_gets_the_ability_this_copy_is_cast_with(monkeypatch):
    spec = SummonSpec(name="Bestial Spirit", build=_never_built)
    abilities: list[Ability | None] = []

    def summons(self, character: CharacterView, slot_level: int) -> list[SummonSpec]:
        abilities.append(self.spell_casting_ability)
        return [spec]

    summon_beast = ClassSpell.named("Summon Beast")
    # monkeypatch.setattr puts the class's own summons() back when the test ends.
    monkeypatch.setattr(summon_beast, "summons", summons)

    spell = SpellFactory.create("Summon Beast", Ability.WISDOM)
    assert spell.summons(_sheet(), 2) == [spec]
    assert abilities == [Ability.WISDOM]


SUMMONING_CLASSES = [
    spell_class
    for spell_class in ClassSpell.all_classes()
    if spell_class.summons is not Spell.summons
]


@pytest.mark.parametrize(
    "spell_class", SUMMONING_CLASSES, ids=[c.rules.name for c in SUMMONING_CLASSES]
)
def test_every_summoning_class_is_summon_tagged(spell_class):
    # A spell that summons a creature carries the Summon chip.
    assert "summon" in spell_class.rules.usage_tags


# ── The 2024 summon spells' stat blocks (content/spells/spell_summons.py) ──

# Rowan: Druid 20, Wisdom 20. Every spell below is cast with Wisdom, so its
# creature's attacks use her spell attack modifier, +5 (Wisdom) + 6
# (Proficiency Bonus) = +11, and its saves her spell save DC, 8 + 11 = 19.
ROWAN_BUILD = "Y2024DruidLandRowanThistledownCharacterBuilder"
SPELL_ATTACK = 11
SPELL_SAVE_DC = 19


@cache
def _rowan():
    return build(ROWAN_BUILD)


def test_rowans_spell_attack_and_save_dc():
    # The numbers every row below is worked out from.
    rowan = _rowan()
    assert rowan.calculate_attack_bonus_for_ability(Ability.WISDOM) == SPELL_ATTACK
    assert rowan.calculate_difficulty_class_for_ability(Ability.WISDOM) == 19
    assert rowan.get_ability_modifier(Ability.WISDOM) == 5


def _summon(spell_name: str, slot_level: int, choice: str) -> ExtendedCombatantData:
    """The stat block Rowan's casting of `spell_name` with a slot of
    `slot_level` makes, with `choice`."""
    spell = SpellFactory.create(spell_name, Ability.WISDOM)
    (spec,) = spell.summons(_rowan(), slot_level)
    assert choice in spec.choices(_rowan())
    return spec.build(_rowan(), SummonContext(choice=choice, slot_level=slot_level))


def _listed(abilities: list[MonsterAbility] | None) -> list[MonsterAbility]:
    """A stat block's section, which a built stat block always has."""
    assert abilities is not None
    return abilities


def _named(abilities: list[MonsterAbility] | None, name: str) -> MonsterAbility:
    (ability,) = [a for a in _listed(abilities) if a.name == name]
    return ability


def _attack_row(stat_block: ExtendedCombatantData, name: str) -> CombatEffect:
    return _named(stat_block.actions, name).combat_effects[0]


# (spell, slot, choice, AC, HP, attack, damage, damage type, reach, range),
# each worked out from the spell's stat block in its text; "L" is the slot's
# level ("the spell's level").
SPIRITS = [
    # Bestial Spirit: AC 11 + L; HP 20 (Air) or 30 (Land, Water) + 5 per
    # level above 2; Rend 1d8 + 4 + L Piercing, reach 5.
    (
        "Summon Beast",
        2,
        "Land",
        13,
        30,
        "Rend",
        "1d8 + 6",
        DamageType.PIERCING,
        5,
        None,
    ),
    ("Summon Beast", 3, "Air", 14, 25, "Rend", "1d8 + 7", DamageType.PIERCING, 5, None),
    # Otherworldly Steed: AC 10 + L; HP 5 + 10 per level; Otherworldly Slam
    # 1d8 + L, Radiant (Celestial), Psychic (Fey) or Necrotic (Fiend).
    (
        "Find Steed",
        2,
        "Fey",
        12,
        25,
        "Otherworldly Slam",
        "1d8 + 2",
        DamageType.PSYCHIC,
        5,
        None,
    ),
    (
        "Find Steed",
        4,
        "Fiend",
        14,
        45,
        "Otherworldly Slam",
        "1d8 + 4",
        DamageType.NECROTIC,
        5,
        None,
    ),
    # Fey Spirit: AC 12 + L; HP 30 + 10 per level above 3; Fey Blade
    # 2d6 + 3 + L Force.
    (
        "Summon Fey",
        3,
        "Fuming",
        15,
        30,
        "Fey Blade",
        "2d6 + 6",
        DamageType.FORCE,
        5,
        None,
    ),
    (
        "Summon Fey",
        5,
        "Tricksy",
        17,
        50,
        "Fey Blade",
        "2d6 + 8",
        DamageType.FORCE,
        5,
        None,
    ),
    # Undead Spirit: AC 11 + L; HP 30 (Ghostly, Putrid) or 20 (Skeletal) +
    # 10 per level above 3; Deathly Touch 1d8 + 3 + L Necrotic, Grave Bolt
    # 2d4 + 3 + L Necrotic (range 150), Rotting Claw 1d6 + 3 + L Slashing.
    (
        "Summon Undead",
        3,
        "Skeletal",
        14,
        20,
        "Grave Bolt",
        "2d4 + 6",
        DamageType.NECROTIC,
        None,
        150,
    ),
    (
        "Summon Undead",
        4,
        "Ghostly",
        15,
        40,
        "Deathly Touch",
        "1d8 + 7",
        DamageType.NECROTIC,
        5,
        None,
    ),
    (
        "Summon Undead",
        3,
        "Putrid",
        14,
        30,
        "Rotting Claw",
        "1d6 + 6",
        DamageType.SLASHING,
        5,
        None,
    ),
    # Giant Insect: AC 11 + L; HP 30 + 10 per level above 4; Poison Jab
    # 1d6 + 3 + L Piercing (plus 1d4 Poison), reach 10; Web Bolt (Spider)
    # 1d10 + 3 + L Bludgeoning, range 60.
    (
        "Giant Insect",
        4,
        "Wasp",
        15,
        30,
        "Poison Jab",
        "1d6 + 7",
        DamageType.PIERCING,
        10,
        None,
    ),
    (
        "Giant Insect",
        6,
        "Spider",
        17,
        50,
        "Web Bolt",
        "1d10 + 9",
        DamageType.BLUDGEONING,
        None,
        60,
    ),
    # Aberrant Spirit: AC 11 + L; HP 40 + 10 per level above 4; Claw
    # (Slaad) 1d10 + 3 + L Slashing, Eye Ray (Beholderkin) 1d8 + 3 + L
    # Psychic (range 150), Psychic Slam (Mind Flayer) 1d8 + 3 + L Psychic.
    (
        "Summon Aberration",
        4,
        "Slaad",
        15,
        40,
        "Claw",
        "1d10 + 7",
        DamageType.SLASHING,
        5,
        None,
    ),
    (
        "Summon Aberration",
        4,
        "Beholderkin",
        15,
        40,
        "Eye Ray",
        "1d8 + 7",
        DamageType.PSYCHIC,
        None,
        150,
    ),
    (
        "Summon Aberration",
        6,
        "Mind Flayer",
        17,
        60,
        "Psychic Slam",
        "1d8 + 9",
        DamageType.PSYCHIC,
        5,
        None,
    ),
    # Construct Spirit: AC 13 + L; HP 40 + 15 per level above 4; Slam
    # 1d8 + 4 + L Bludgeoning.
    (
        "Summon Construct",
        4,
        "Metal",
        17,
        40,
        "Slam",
        "1d8 + 8",
        DamageType.BLUDGEONING,
        5,
        None,
    ),
    (
        "Summon Construct",
        5,
        "Clay",
        18,
        55,
        "Slam",
        "1d8 + 9",
        DamageType.BLUDGEONING,
        5,
        None,
    ),
    # Elemental Spirit: AC 11 + L; HP 50 + 10 per level above 4; Slam
    # 1d10 + 4 + L, Fire (Fire), Cold (Water), Lightning (Air), Bludgeoning (Earth).
    (
        "Summon Elemental",
        4,
        "Fire",
        15,
        50,
        "Slam",
        "1d10 + 8",
        DamageType.FIRE,
        5,
        None,
    ),
    (
        "Summon Elemental",
        5,
        "Water",
        16,
        60,
        "Slam",
        "1d10 + 9",
        DamageType.COLD,
        5,
        None,
    ),
    (
        "Summon Elemental",
        4,
        "Air",
        15,
        50,
        "Slam",
        "1d10 + 8",
        DamageType.LIGHTNING,
        5,
        None,
    ),
    (
        "Summon Elemental",
        4,
        "Earth",
        15,
        50,
        "Slam",
        "1d10 + 8",
        DamageType.BLUDGEONING,
        5,
        None,
    ),
    # Animated Object: AC 15; HP 10 (Medium or smaller), 20 (Large), 40
    # (Huge); Slam Force 1d4 + 3 (Medium or smaller), 2d6 + 3 + modifier
    # (Large), 2d12 + 3 + modifier (Huge), +1d4 / 1d6 / 1d12 per level above
    # 5. Rowan's Wisdom modifier is +5.
    (
        "Animate Objects",
        5,
        "Medium or smaller",
        15,
        10,
        "Slam",
        "1d4 + 3",
        DamageType.FORCE,
        5,
        None,
    ),
    (
        "Animate Objects",
        6,
        "Large",
        15,
        20,
        "Slam",
        "3d6 + 8",
        DamageType.FORCE,
        5,
        None,
    ),
    (
        "Animate Objects",
        5,
        "Huge",
        15,
        40,
        "Slam",
        "2d12 + 8",
        DamageType.FORCE,
        5,
        None,
    ),
    # Celestial Spirit: AC 11 + L (+ 2 Defender only); HP 40 + 10 per level above 5; Radiant
    # Bow (Avenger) 2d6 + 2 + L, range 600; Radiant Mace (Defender)
    # 1d10 + 3 + L.
    (
        "Summon Celestial",
        5,
        "Avenger",
        16,
        40,
        "Radiant Bow",
        "2d6 + 7",
        DamageType.RADIANT,
        None,
        600,
    ),
    (
        "Summon Celestial",
        6,
        "Defender",
        19,
        50,
        "Radiant Mace",
        "1d10 + 9",
        DamageType.RADIANT,
        5,
        None,
    ),
    # Draconic Spirit: AC 14 + L; HP 50 + 10 per level above 5; Rend
    # 1d6 + 4 + L Piercing, reach 10.
    (
        "Summon Dragon",
        5,
        "Fire",
        19,
        50,
        "Rend",
        "1d6 + 9",
        DamageType.PIERCING,
        10,
        None,
    ),
    (
        "Summon Dragon",
        7,
        "Acid",
        21,
        70,
        "Rend",
        "1d6 + 11",
        DamageType.PIERCING,
        10,
        None,
    ),
    # Fiendish Spirit: AC 12 + L; HP 50 (Demon), 40 (Devil) or 60
    # (Yugoloth) + 15 per level above 6; Bite (Demon) 1d12 + 3 + L
    # Necrotic; Claws (Yugoloth) 1d8 + 3 + L Slashing; Fiery Strike (Devil)
    # 2d6 + 3 + L Fire, reach 5 or range 150.
    (
        "Summon Fiend",
        6,
        "Demon",
        18,
        50,
        "Bite",
        "1d12 + 9",
        DamageType.NECROTIC,
        5,
        None,
    ),
    (
        "Summon Fiend",
        7,
        "Devil",
        19,
        55,
        "Fiery Strike",
        "2d6 + 10",
        DamageType.FIRE,
        5,
        150,
    ),
    (
        "Summon Fiend",
        6,
        "Yugoloth",
        18,
        60,
        "Claws",
        "1d8 + 9",
        DamageType.SLASHING,
        5,
        None,
    ),
]


@pytest.mark.parametrize(
    "spell, slot, choice, ac, hp, attack, damage, damage_type, reach, range_ft",
    SPIRITS,
    ids=[f"{row[0]}-{row[2]}-{row[1]}" for row in SPIRITS],
)
def test_a_summon_spells_stat_block(
    spell, slot, choice, ac, hp, attack, damage, damage_type, reach, range_ft
):
    stat_block = _summon(spell, slot, choice)
    assert (stat_block.ac, stat_block.hp, stat_block.max_hp) == (ac, hp, hp)
    row = _attack_row(stat_block, attack)
    assert row.attack_bonus == SPELL_ATTACK
    assert (row.damage[0].dice, row.damage[0].damage_type) == (
        Dice.parse(damage),
        damage_type,
    )
    assert (row.reach_ft, row.range_ft) == (reach, range_ft)


def test_poison_jab_also_deals_1d4_poison():
    jab = _attack_row(_summon("Giant Insect", 4, "Centipede"), "Poison Jab")
    assert [(d.dice, d.damage_type) for d in jab.damage] == [
        (Dice.parse("1d6 + 7"), DamageType.PIERCING),
        (Dice.parse("1d4"), DamageType.POISON),
    ]


@pytest.mark.parametrize(
    "spell, slot, choice, attacks",
    [
        # "a number of attacks equal to half this spell's level (round down)"
        ("Summon Beast", 3, "Land", "The spirit makes 1 Rend attack."),
        ("Summon Celestial", 5, "Avenger", "The spirit makes 2 attacks."),
        ("Giant Insect", 6, "Wasp", "The insect makes 3 attacks."),
        # "... equal to half the spell's level (round down), and it uses
        # Breath Weapon."
        (
            "Summon Dragon",
            5,
            "Fire",
            "The spirit makes 2 Rend attacks. It also uses Breath Weapon.",
        ),
    ],
)
def test_multiattack_makes_half_the_spells_level_in_attacks(
    spell, slot, choice, attacks
):
    multiattack = _named(_summon(spell, slot, choice).actions, "Multiattack")
    assert multiattack.description == attacks


def test_the_forms_attacks_and_speeds_follow_the_choice():
    # Web Bolt is the Spider's alone; Fly 40 the Wasp's.
    spider = _summon("Giant Insect", 4, "Spider")
    wasp = _summon("Giant Insect", 4, "Wasp")
    assert "Web Bolt" in [a.name for a in _listed(spider.actions)]
    assert "Web Bolt" not in [a.name for a in _listed(wasp.actions)]
    assert (spider.speed_fly_ft, wasp.speed_fly_ft) == (None, 40)


def test_a_steed_flies_only_from_a_level_4_spell():
    # "Fly 60 ft. (requires level 4+ spell)".
    assert _summon("Find Steed", 3, "Celestial").speed_fly_ft is None
    assert _summon("Find Steed", 4, "Celestial").speed_fly_ft == 60


def test_the_spirits_saves_use_the_casters_spell_save_dc():
    (spew,) = _listed(_summon("Giant Insect", 4, "Centipede").bonus_actions)
    assert f"DC {SPELL_SAVE_DC}" in spew.description


def test_animate_objects_animates_as_many_as_the_modifier_allows():
    # The maximum is the spellcasting ability modifier (+5): a Medium or
    # smaller object counts as one (5 of them), a Large one as two (2), a
    # Huge one as three (1).
    spell = SpellFactory.create("Animate Objects", Ability.WISDOM)
    (spec,) = spell.summons(_rowan(), 5)
    counts = {
        size: spec.count(_rowan(), SummonContext(choice=size, slot_level=5))
        for size in spec.choices(_rowan())
    }
    assert counts == {"Medium or smaller": 5, "Large": 2, "Huge": 1}
    assert spec.max_out is None


@pytest.mark.parametrize(
    "spell, lifetime, seconds",
    [
        # Concentration, up to 1 hour / 10 minutes / 1 minute.
        ("Summon Beast", SummonLifetime.CONCENTRATION, 3600),
        ("Giant Insect", SummonLifetime.CONCENTRATION, 600),
        ("Animate Objects", SummonLifetime.CONCENTRATION, 60),
        # Find Steed is Instantaneous: the steed stays until it drops to 0
        # Hit Points, you die or you summon another.
        ("Find Steed", SummonLifetime.UNTIL_DISMISSED, None),
    ],
)
def test_a_summon_lasts_as_long_as_its_spell(spell, lifetime, seconds):
    (spec,) = SpellFactory.create(spell, Ability.WISDOM).summons(_rowan(), 5)
    assert (spec.lifetime, spec.duration_seconds) == (lifetime, seconds)


def test_the_steed_disappears_when_you_die():
    (spec,) = SpellFactory.create("Find Steed", Ability.WISDOM).summons(_rowan(), 2)
    assert spec.drops_with_owner
    assert (spec.max_out, spec.when_full) == (1, WhenFull.REPLACES)


def test_a_copy_with_no_casting_ability_summons_nothing():
    # The game's copy (cast by someone who doesn't know the spell) has no
    # ability to take the spell attack modifier from.
    assert SpellFactory.create("Summon Beast").summons(_rowan(), 2) == []


def test_a_form_the_spell_doesnt_offer_is_refused():
    spell = SpellFactory.create("Summon Beast", Ability.WISDOM)
    (spec,) = spell.summons(_rowan(), 2)
    with pytest.raises(ValueError):
        spec.build(_rowan(), SummonContext(choice="Lava", slot_level=2))
