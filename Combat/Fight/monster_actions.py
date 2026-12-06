"""A monster's abilities as the combat UI uses them on its turn: to-hit bonus,
damage dice, save DC and how often it can be used, from the combat effects
and fields written on each (MonsterAbility.combat_effects, recharge, ...), so
that freeform abilities and structured ones work the same. A saved fight's
are objects again once it loads (upgrade_ability_keys). Nothing here reads
an ability's text:
generate_monsters.py writes the effects from it
(Combat/Fight/monster_effect_text.py, Notes/explicit-attributes-plan.md
Phase 4.3), and an older log's are read as it loads (upgrade_ability_keys)."""

import dataclasses
import re

import attr

from Core.Definitions import DamageType
from Core.Dice import Dice
from Model.Content.CombatEffect import CombatEffect, EffectRoll, attack_kind_of
from Model.Content.CombatModifiers import AttackKind
from Model.Creatures.Combatants import DamageTypeEntry
from Model.Creatures.MonsterAbilities import (
    MonsterAbility,
    MonsterCast,
    builds_its_effects,
    stated_reach_and_range,
)
from Model.Creatures.MonsterAbilityText import ABILITY_FIELDS, name_alone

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
    # Its attack's (reach_ft, range_ft, long_range_ft): its attack effect's
    # fields (stated_reach_and_range); None when it states neither.
    stated_range: tuple[int | None, int | None, int | None] | None = None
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
        return attack_kind_of(self.stated_range[0], self.stated_range[1])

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
        stated_range=stated_reach_and_range(ability),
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


def upgrade_ability_keys(char: dict) -> dict:
    """A monster's combat dict from a log, in place: its abilities, which
    the log holds as dicts (MonsterAbility.to_dict), as MonsterAbility
    objects again (MonsterAbility.from_dict), so the fight reads one shape.
    One logged before abilities had their fields (recharge, uses, cost,
    casts, turn start) or combat effects gets them read from its text once
    (Combat/Fight/monster_effect_text.py). A log leaves out the fields at
    their defaults and an ability's effects when it has none, so an ability
    dict without any is read: for a stat block that gives what it had, as
    its fields and effects say what its text does
    (tests/test_monster_ability_text.py, tests/test_monster_effect_text.py).
    One with any is kept as logged. An attack effect logged before it had
    its reach and range (Phase 4.5) gets them from the text the same way.
    One whose class now builds its effects from its fields (an
    AttackAbility) comes back as a plain MonsterAbility with the effects it
    had then, logged or read from its text the same way: its fields alone
    wouldn't give its riders (Molten Strike's Prone). None of this reads one that to_dict wrote (it has
    a `type`)."""
    from Combat.Fight.monster_effect_text import (
        read_ability_effects,
        read_ability_fields,
    )

    logged: list[tuple[str, int, dict]] = []
    for section in ABILITY_SECTIONS:
        abilities = char.get(section) or []
        for i, ability in enumerate(abilities):
            if isinstance(ability, dict):
                logged.append((section, i, ability))
                abilities[i] = MonsterAbility.from_dict(ability)
    # Read once every section is objects: a field's reading asks for the
    # names of the monster's other abilities (picker_names).
    for section, i, data in logged:
        ability = char[section][i]
        if "type" in data:
            # to_dict wrote it: it has all it had. It logs no effects for a
            # class that builds them, so ones it has were logged before.
            if builds_its_effects(ability) and "combat_effects" in data:
                char[section][i] = _as_logged(ability, data)
            continue
        if builds_its_effects(ability):
            ability = _as_logged(ability, data)
        if not any(k in data for k in ABILITY_FIELDS):
            read = read_ability_fields(char, ability, section)
            ability = dataclasses.replace(ability, **read)
        if "combat_effects" not in data:
            effects = read_ability_effects(ability, section)
            ability = dataclasses.replace(ability, combat_effects=effects)
        else:
            ability = _with_reach_and_range(ability)
        char[section][i] = ability
    return char


def _as_logged(ability: MonsterAbility, data: dict) -> MonsterAbility:
    """`ability`, logged before `type` as a class that now builds its
    effects, as a plain MonsterAbility of its name, its text, the fields
    every ability has, and the effects its log holds, if any
    (upgrade_ability_keys)."""
    kept = {
        f.name: getattr(ability, f.name)
        for f in dataclasses.fields(MonsterAbility)
        if f.name != "combat_effects"
    }
    kept["description"] = data.get("description", ability.description)
    effects = tuple(CombatEffect.from_dict(e) for e in data.get("combat_effects", ()))
    return MonsterAbility(**kept, combat_effects=effects)


def _with_reach_and_range(ability: MonsterAbility) -> MonsterAbility:
    """`ability` with its attack effects that state no reach or range given
    the ones its text does (upgrade_ability_keys)."""
    from Combat.Fight.monster_effect_text import read_reach_and_range

    stated = None
    effects = []
    for effect in ability.combat_effects:
        if effect.roll == EffectRoll.ATTACK and not (
            effect.reach_ft or effect.range_ft or effect.long_range_ft
        ):
            if stated is None:
                stated = read_reach_and_range(ability.description)
            reach, normal, far = stated
            found = {"reach_ft": reach, "range_ft": normal, "long_range_ft": far}
            effect = attr.evolve(
                effect, **{k: v for k, v in found.items() if v is not None}
            )
        effects.append(effect)
    return dataclasses.replace(ability, combat_effects=tuple(effects))


DAMAGE_ENTRY_KEYS = (
    "damage_vulnerabilities",
    "damage_resistances",
    "damage_immunities",
)


def upgrade_damage_entries(char: dict) -> dict:
    """char's damage vulnerabilities, resistances and immunities, which a
    log holds as dicts, as DamageTypeEntry objects again, in place."""
    for key in DAMAGE_ENTRY_KEYS:
        if key in char:
            char[key] = [
                DamageTypeEntry.from_dict(e) if isinstance(e, dict) else e
                for e in char[key] or []
            ]
    return char


def first_number(value) -> int | None:
    """The number an AC starts with: a monster's is a number, a player's a
    text like "18 (with Shield) and 16 (without Shield)"."""
    match = re.match(r"\s*(\d+)", str(value))
    return int(match.group(1)) if match else None
