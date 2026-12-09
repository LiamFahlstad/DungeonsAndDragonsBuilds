"""A monster's abilities as the combat UI uses them on its turn: to-hit bonus,
damage dice, save DC and how often it can be used, from the combat effects
and fields written on each (MonsterAbility.combat_effects, recharge, ...), so
that freeform abilities and structured ones work the same. Nothing here
reads an ability's text: generate_monsters.py writes the effects from it
(Combat/Fight/monster_effect_text.py, Notes/explicit-attributes-plan.md
Phase 4.3)."""

import re

import attr

from Combat.Arena.ranges import AttackRange, stated_range
from Core.Definitions import DamageType
from Core.Dice import Dice
from Model.Content.CombatEffect import CombatEffect, EffectRoll, attack_kind_of
from Model.Content.CombatModifiers import AttackKind
from Model.Creatures.MonsterAbilities import (
    AttackDistances,
    MonsterAbility,
    MonsterCast,
)
from Model.Creatures.MonsterAbilityText import name_alone

# The stat blocks don't record this; nearly every legendary creature has 3.
LEGENDARY_ACTIONS_PER_ROUND = 3

# The sections of a stat block shown on a monster's turn, as (key, title).
ACTION_SECTIONS = (
    ("actions", "Actions"),
    ("bonus_actions", "Bonus Actions"),
    ("reactions", "Reactions"),
    ("legendary_actions", "Legendary Actions"),
)

DAMAGE_TYPE_NAMES = {t.value.lower(): t.value for t in DamageType}
_MINUS_SIGNS = "−–"
_DICE = rf"\d+d\d+(?:\s*[+{_MINUS_SIGNS}-]\s*\d+)?"
DAMAGE = re.compile(
    rf"(?:\d+\s*\(\s*(?P<dice>{_DICE})\s*\)|(?P<bare>{_DICE})|(?P<flat>\d+))"
    r"\s+(?:(?P<type>[A-Za-z]+)(?P<or>\s+or\s+[A-Za-z]+)?\s+)?damage"
)
JOINED = re.compile(r",?\s*(?:plus|and)\s+")


@attr.frozen
class DamageRoll:
    # 2d6 + 3, or 4 for a flat amount; text ("2d6 + 3") is read as it's built.
    dice: Dice = attr.field(converter=Dice.coerce)
    damage_type: str | None  # None when the monster chooses it as it attacks


@attr.frozen
class MonsterAction:
    name: str
    description: str
    to_hit: int | None = None
    save_ability: str | None = None
    save_dc: int | None = None
    half_on_save: bool = False
    damage: tuple[DamageRoll, ...] = attr.field(factory=tuple)
    recharge_on: int | None = None  # the lowest d6 that brings it back
    per_day: int | None = None
    legendary_cost: int = 0
    # What its first effect says for the GM (its rider, a save its hit
    # forces), shown as it hits.
    notes: tuple[str, ...] = ()
    # The conditions its attack's hit gives (its first effect's: Molten
    # Strike's Prone), which its button's hit gives too (DI-082).
    conditions: tuple[str, ...] = ()
    # What its stat block says using it does (MonsterAbility.combat_effects),
    # one per way to use it, each a picker row; () for one that has nothing
    # to apply (Multiattack).
    effects: tuple[CombatEffect, ...] = ()
    # How far its attack goes, as its attack effect states
    # (MonsterAbility.stated_distances); None when it states neither.
    stated_range: AttackDistances | None = None
    # The spells it casts, and the other ability it makes or uses
    # (MonsterAbility's fields of those names).
    casts: tuple[MonsterCast, ...] = ()
    uses_ability: str = ""
    moves_first: bool = False

    @property
    def is_limited(self) -> bool:
        return self.recharge_on is not None or self.per_day is not None

    @property
    def attack_kind(self) -> AttackKind | None:
        """Whether its attack is melee or ranged, from its reach and range
        (attack_kind_of: only a reach is melee); None when it isn't an
        attack, could be either ("Melee or Ranged Attack Roll") or states
        neither."""
        if self.to_hit is None or self.stated_range is None:
            return None
        return attack_kind_of(self.stated_range.reach_ft, self.stated_range.range_ft)

    @property
    def is_rollable(self) -> bool:
        return self.to_hit is not None or bool(self.damage)

    @property
    def summary(self) -> str:
        """Its numbers, as they read on its button."""
        parts = []
        if self.to_hit is not None:
            parts.append(f"{self.to_hit:+d}")
        if self.save_ability is not None:
            parts.append(f"DC {self.save_dc or '?'} {self.save_ability[:3]}")
        parts += [
            f"{roll.dice} {roll.damage_type or '(type of its choice)'}"
            for roll in self.damage
        ]
        if self.half_on_save:
            parts.append("half on save")
        return "  ".join(parts)


def monster_action_range(
    action: MonsterAction | None, name: str = ""
) -> AttackRange | None:
    """A stat block's attack's reach and range (a MonsterAction): its attack
    effect's fields, or a structured attack's (stated_range); None when it
    states neither."""
    return stated_range(action.stated_range if action is not None else None, name)


def legendary_actions_left(char: dict) -> int:
    """How many legendary actions char can still use before its next turn."""
    if not char.get("legendary_actions"):
        return 0
    return char.get("legendary_actions_left", LEGENDARY_ACTIONS_PER_ROUND)


def is_spent(char: dict, action: MonsterAction) -> bool:
    """Whether char has used up a recharge or per-day action."""
    return char.get("spent_abilities", {}).get(action.name, 0) >= (action.per_day or 1)


def legendary_resistances_left(char: dict) -> int:
    return char.get("legendary_resistances_left", char.get("legendary_resistances", 0))


def parse_action(ability: MonsterAbility, legendary: bool = False) -> MonsterAction:
    """What an ability rolls and costs, from its combat effects and fields
    (MonsterAbility): its first effect's attack or save and damage, for the
    turn column's buttons, or for an attack whose hit forces a save, that
    save's (its HIT-triggered effect after it); a recharge, uses per day, a
    legendary action's cost; the spells it casts and the ability it uses."""
    name, description = ability.name, ability.description
    effects = ability.combat_effects
    first = effects[0] if effects else None
    save = None
    if first is not None and first.roll == EffectRoll.SAVE:
        save = first
    elif first is not None and first.roll == EffectRoll.ATTACK:
        save = next(
            (
                e
                for e in effects[1:]
                if e.roll == EffectRoll.SAVE
                and e.trigger is not None
                and e.trigger.after == name
            ),
            None,
        )
    return MonsterAction(
        name=name,
        description=description,
        to_hit=(
            first.attack_bonus
            if first is not None and first.roll == EffectRoll.ATTACK
            else None
        ),
        save_ability=save.save_ability.value if save and save.save_ability else None,
        save_dc=save.dc if save is not None else None,
        half_on_save=save.half_on_success if save is not None else False,
        damage=tuple(
            DamageRoll(d.dice, d.damage_type.value if d.damage_type else None)
            for d in (first.damage if first is not None else ())
        ),
        notes=first.notes if first is not None else (),
        conditions=(
            tuple(str(c.name) for c in first.conditions)
            if first is not None and first.roll == EffectRoll.ATTACK
            else ()
        ),
        effects=effects,
        recharge_on=ability.recharge,
        per_day=ability.per_day,
        legendary_cost=ability.legendary_cost if legendary else 0,
        stated_range=ability.stated_distances(),
        casts=ability.casts,
        uses_ability=ability.uses_ability,
        moves_first=ability.moves_first,
    )


def monster_actions(char: dict) -> list[tuple[str, list[MonsterAction]]]:
    """char's stat-block sections that have anything in them, parsed."""
    return [
        (
            title,
            [
                parse_action(ability, legendary=key == "legendary_actions")
                for ability in char[key]
            ],
        )
        for key, title in ACTION_SECTIONS
        if char.get(key)
    ]


def start_of_turn_traits(char: dict) -> list[tuple[str, str]]:
    """char's traits that do something at the start of its turn, as (name,
    the sentence saying what: its `at_turn_start`)."""
    found = []
    for trait in char.get("traits") or []:
        if trait.at_turn_start:
            found.append((trait.name, trait.at_turn_start))
    return found


ABILITY_SECTIONS = (
    "traits",
    "actions",
    "bonus_actions",
    "reactions",
    "legendary_actions",
    "lair_actions",
    "mythic_actions",
)


def picker_names(char) -> set[str]:
    """The names, lowercased and without their "(Recharge ...)", of the
    abilities the picker knows by name, which another can use (its action
    sections' and the traits with combat effects written on them).
    `char` is a combat dict or a stat block."""

    def get(key):
        if isinstance(char, dict):
            return char.get(key) or []
        return getattr(char, key, None) or []

    abilities = [a for key, _ in ACTION_SECTIONS for a in get(key)]
    abilities += [t for t in get("traits") if t.combat_effects]
    return {name_alone(a.name).lower() for a in abilities}


def first_number(value) -> int | None:
    """The number an AC starts with: a monster's is a number, a player's a
    text like "18 (with Shield) and 16 (without Shield)"."""
    match = re.match(r"\s*(\d+)", str(value))
    return int(match.group(1)) if match else None
