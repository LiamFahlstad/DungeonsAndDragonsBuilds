"""Golden rows of the combat UI's Custom Effect picker (combat/fight/picker/):
every row of each campaign party member and of the homebrew monsters that
describe their abilities, and every spell with combat effects, cast by a
monster with a known DC and attack bonus.

A change to how a spell, feature or monster ability fills the form shows up
here as a field-by-field diff. Read it before regenerating with
UPDATE_SNAPSHOTS=1: a row that changed without meaning to is a bug
(Notes/active/combat-effects-plan/, Q1).
"""

import re

import pytest

from engine.creatures.monster_abilities import MonsterAbility

from content.spells.spell_factory import SpellFactory
from combat.fight.picker.effect_options import ALL_SPELLS, effect_options
from content.monsters.cr_0.monsters_homebrew import DwarfLifeCleric
from content.monsters.cr_1.monsters_homebrew import HumanPaladinOfDevotion
from content.monsters.cr_3.monsters_homebrew import MirelleTheGildedKnight
from content.monsters.cr_5.monsters_homebrew import MiraPrincessOfTheLoop
from combat.fight.new_combatant import (
    combatant_from_character,
    combatant_from_stat_block,
)
from combat_effects.modifiers import modifier_to_dict
from campaigns import CAMPAIGNS
from tests._combat_ui import check_golden
from tests._snapshot_helpers import SNAPSHOT_DIR

# One file per test: the tests run in parallel, and each rewrites its own.
GOLDEN_DIR = SNAPSHOT_DIR / "picker_rows"


def _check(key: str, rows: dict) -> None:
    name = re.sub(r"[^A-Za-z0-9]+", "_", key).strip("_")
    check_golden(GOLDEN_DIR / f"{name}.json", key, rows)


# What a row fills in and shows; tooltip (the rules text) and the monster
# action it spends are left out.
_FIELDS = (
    "row_name",
    "summary",
    "note",
    "roll",
    "ability",
    "dc",
    "bonus",
    "half_on_save",
    "repeat_save",
    "damage",
    "amount_kind",
    "upcast",
    "condition",
    "duration_seconds",
    "until",
    "slot_level",
    "spell_level",
    "action_cost",
    "concentration",
    "counts_uses",
    "feature_name",
    "spell_name",
    "is_unavailable",
    "is_described",
)

MEMBERS = [
    (name, builder)
    for name, campaign in sorted(CAMPAIGNS.items())
    for builder in campaign.config.party.members
]
MONSTERS = [
    DwarfLifeCleric,
    HumanPaladinOfDevotion,
    MirelleTheGildedKnight,
    MiraPrincessOfTheLoop,
]
CASTER = {
    "name": "Caster",
    "actions": [
        MonsterAbility(
            name="Spellcasting",
            description="It casts a spell (spell save DC 15, +7 to hit with spell attacks).",
        )
    ],
    # What the text says, as the stat block's fields the fight reads.
    "spell_save_dc": 15,
    "spell_attack_bonus": 7,
}


def _row(option) -> dict:
    row = {field: getattr(option, field) for field in _FIELDS}
    row["slot_level"] = repr(option.slot_level)  # a PactSlot isn't a plain level
    row["ability"] = option.ability.short_name if option.ability else None
    row["upcast"] = ["" if more is None else str(more) for more in option.upcast]
    if option.until is not None:  # as the pair a CombatCondition says it in
        row["until"] = [option.until.edge.value, option.until.of.value]
    if not isinstance(option.repeat_save, bool):  # a RepeatSave (Sleep's)
        row["repeat_save"] = option.repeat_save.to_dict()
    # Only the rows whose badges give modifiers (Bless, Shield of Faith) say
    # so, so the rows of all the others read as they did.
    if option.badge_modifiers:
        row["badge_modifiers"] = {
            badge: [modifier_to_dict(m) for m in modifiers]
            for badge, modifiers in option.badge_modifiers
        }
    # Likewise only the rows that end conditions (Lay on Hands: end Poisoned).
    if option.ends_conditions:
        row["ends_conditions"] = list(option.ends_conditions)
    # Likewise only the rows that need one on their user (Frenzy: Rage).
    if option.needs_conditions:
        row["needs_conditions"] = list(option.needs_conditions)
    # Likewise only the rows that go on their user (Second Wind), and those
    # that say how many they may target (Bless).
    if option.targets_self:
        row["targets_self"] = True
    if option.target_count is not None:
        row["targets"] = [option.target_count, option.target_upcast]
    # Likewise only the rows with a trigger (Hill's Tumble).
    if option.trigger is not None:
        row["trigger"] = option.trigger.to_dict()
    # Likewise only the rows that take damage off a hit (Deflect Attacks).
    if option.damage_reduction is not None:
        row["damage_reduction"] = str(option.damage_reduction)
    # Likewise only the rows with an area (Fireball's Sphere), and those
    # that take cover away (Sacred Flame).
    if option.area is not None:
        row["area"] = option.area.to_dict()
    if option.ignores_cover:
        row["ignores_cover"] = True
    return row


def _rows(char: dict, all_spells=()) -> dict:
    """Each row by category and name ("Features | Turn Undead"), so a row
    added or removed shows as just that in a diff; a second row of the same
    name gets " #2"."""
    rows: dict = {}
    for title, options in effect_options(char, all_spells=list(all_spells)):
        for option in options:
            key = f"{title} | {option.name}"
            number = 2
            while key in rows:
                key = f"{title} | {option.name} #{number}"
                number += 1
            rows[key] = _row(option)
    return rows


@pytest.mark.parametrize(
    "campaign, builder",
    MEMBERS,
    ids=[f"{campaign}-{builder.__name__}" for campaign, builder in MEMBERS],
)
def test_a_party_members_rows(campaign, builder):
    char = combatant_from_character(builder().build())
    _check(f"{campaign}/{builder.__name__}", _rows(char))


@pytest.mark.parametrize("monster", MONSTERS, ids=[m.__name__ for m in MONSTERS])
def test_a_monsters_rows(monster):
    char = combatant_from_stat_block(monster())
    _check(f"monster/{monster.__name__}", _rows(char))


def test_every_described_spell():
    described = sorted(
        (s for s in SpellFactory.all_spells() if s.combat_effects() is not None),
        key=lambda spell: (spell.level, spell.name),
    )
    rows = _rows(CASTER, described)
    # Alarm and the like aren't in All spells: nothing to apply.
    spells = {k: v for k, v in rows.items() if k.startswith(ALL_SPELLS)}
    _check("caster/described spells", spells)
