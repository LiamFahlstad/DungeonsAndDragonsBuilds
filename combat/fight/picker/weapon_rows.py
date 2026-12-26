"""A character's weapon rows in the Custom Effect picker, and a spell's rows
for an attack with the weapon used in its casting (CombatEffect.weapon:
True Strike, Green-Flame Blade, Booming Blade), or a feature's for an
attack with one of its owner's weapons (Retaliation's) or the one just used
(Horde Breaker's: each weapon's row comes after that weapon's attacks only).
effect_options builds every other row and calls these. Nothing here is
rolled or spent, and nothing imports Qt.

A spell's weapon row is the spell's row (its cost, its Concentration, its
badges and later steps) with the weapon's attack bonus and damage, and the
spell's own damage added on a hit (the cantrip's extra dice). It is a
weapon attack with that weapon (EffectOption.weapon), so what comes after
one comes after it too: Sneak Attack, Divine Favor's damage, the weapon's
mastery."""

import re
from dataclasses import dataclass, replace

import attr

from combat.turns import ActionCost
from rules.dice import Dice
from rules.weapons import WeaponDamageRolls, WeaponProperty
from combat_effects.combat_effect import EffectRoll, WeaponAttack
from combat_effects.modifiers import AttackKind
from combat_effects.triggers import TriggerAim, TriggerEvent
from engine.items.unarmed_strike_effects import (
    UNARMED_STRIKE_RULES,
    unarmed_strike_effects,
)
from engine.items.weapon import AbstractWeapon, BonusPart
from engine.items.weapon_mastery_effects import (
    MASTERY_RULES,
    mastery_effects,
    mastery_note,
)
from engine.character.character import Character

from ..attack_action import attack_action_cost
from ..monster_actions import DamageRoll
from ..saves import EffectOption, condition_names, damage_text, OptionKind
from ..wild_shape import current_form
from .described import described_option


def weapon_options(
    char: dict, weapon: AbstractWeapon, sheet: Character
) -> list[EffectOption]:
    """A weapon's row, then its mastery's when char has that mastery, or an
    Unarmed Strike's Grapple and Shove rows."""
    return [
        weapon_option(char, weapon, sheet),
        *_mastery_options(char, weapon, sheet),
        *_shove_options(char, weapon, sheet),
    ]


def _shove_options(
    char: dict, weapon: AbstractWeapon, sheet: Character
) -> list[EffectOption]:
    """An Unarmed Strike's Grapple and Shove, a row for each choice
    (engine/items/unarmed_strike_effects.py): "Unarmed Strike: Shove (push)"
    moves its target 5 feet on the battle map, and the Grapple's target
    names its grappler. Each is one of the
    Attack action's attacks, costing the Action as the weapon's row does."""
    if not weapon.is_unarmed_strike:
        return []
    acted = char.get("action_uses", {}).get(ActionCost.ACTION, 0) > 0
    return [
        described_option(
            char,
            effect,
            name=weapon.name,
            kind=OptionKind.WEAPON,
            tooltip=UNARMED_STRIKE_RULES,
            action_cost=None if acted else ActionCost.ACTION,
        )
        for effect in unarmed_strike_effects(weapon, sheet)
    ]


def _mastery_options(
    char: dict, weapon: AbstractWeapon, sheet: Character
) -> list[EffectOption]:
    """The row of the weapon's mastery property, if char has its mastery
    (engine/items/weapon_mastery_effects.py): "Longsword: Sap", which the
    simulator applies or asks about as the weapon hits or misses. It
    spends nothing: the attack did. Its summary says when, as a monster's
    rider's does ("on a hit, deals damage")."""
    mastery = weapon.mastery
    if mastery is None or not has_mastery(char, weapon):
        return []
    options = []
    for effect in mastery_effects(weapon, sheet):
        option = described_option(
            char,
            effect,
            name=weapon.name,
            kind=OptionKind.WEAPON,
            tooltip=MASTERY_RULES[mastery],
            weapon_attack=effect.roll == EffectRoll.ATTACK or None,
        )
        trigger = effect.trigger
        assert trigger is not None
        when = ["on a miss" if trigger.event is TriggerEvent.MISS else "on a hit"]
        if trigger.needs_damage:
            when.append("deals damage")
        if trigger.largest_target is not None:
            when.append(f"{trigger.largest_target.value} or smaller")
        if trigger.once_per_turn:
            when.append("once per turn")
        if trigger.aim is TriggerAim.ANOTHER:
            when.append("another creature")
        options.append(
            replace(option, summary=f"{option.summary}  {', '.join(when)}".strip())
        )
    return options


def wielded_weapons(char: dict) -> list[AbstractWeapon]:
    """The weapons char attacks with: a player's own, but none in a Wild
    Shape form, whose limbs handle objects instead (Wild Shape); the form's
    attacks are among its actions."""
    if current_form(char) is not None:
        return []
    return char.get("_weapons_objects") or []


# What an ExtraDamage's note says when the weapon doesn't always deal it.
_NOT_ALWAYS = re.compile(r"\b(?:activate|chosen|when|while|if|only)\b", re.IGNORECASE)


def has_mastery(char: dict, weapon: AbstractWeapon) -> bool:
    """Whether char can use the weapon's mastery property."""
    if weapon.mastery is None:
        return False
    return weapon.has_mastery(char.get("_weapon_masteries") or [])


@dataclass(frozen=True)
class WeaponHit:
    """What a hit with a weapon deals, and notes on extra damage it doesn't
    always deal."""

    rolls: tuple[DamageRoll, ...]
    notes: tuple[str, ...]


def weapon_rolls(
    weapon: AbstractWeapon, sheet: Character, change: int = 0
) -> WeaponHit:
    """What a hit deals, as the sheet's weapon card has it (its flat bonus
    `change` more: another ability's modifier instead), and a note for
    extra damage it doesn't always deal. A die of 1 is an Unarmed Strike's
    flat 1, which a critical hit doesn't double."""
    damage_roll = weapon.get_damage_roll(sheet)
    bonus = weapon.calculate_damage_bonus_int(sheet) + change
    if damage_roll is WeaponDamageRolls.D1:
        dice = Dice(bonus=max(1 + bonus, 0))
    else:
        dice = damage_roll.value + bonus
    rolls = [DamageRoll(dice, weapon.damage_type.value)]
    notes = []
    for extra in weapon.extra_damage:
        if _NOT_ALWAYS.search(extra.note or ""):
            notes.append(f"Not counted: {extra.format_damage()} ({extra.note}).")
        else:
            rolls.append(DamageRoll(extra.damage_roll.value, extra.damage_type.value))
    return WeaponHit(tuple(rolls), tuple(notes))


def weapon_option(char: dict, weapon: AbstractWeapon, sheet: Character) -> EffectOption:
    """An attack with the weapon: the Action and all the Attack action's
    attacks while char hasn't used its Action this turn, one free one after
    (attack_action.py: Extra Attack); an Opportunity Attack is the GM's."""
    bonus = weapon.calculate_total_attack_roll_bonus_int(sheet)
    hit = weapon_rolls(weapon, sheet)
    rolls, notes = hit.rolls, list(hit.notes)
    if has_mastery(char, weapon) and mastery_note(weapon):
        notes.append(mastery_note(weapon))
    return EffectOption(
        name=weapon.name,
        kind=OptionKind.WEAPON,
        summary=f"{bonus:+d}  {damage_text(rolls)}",
        tooltip=weapon.description_text,
        note=" ".join(notes),
        roll=EffectRoll.ATTACK,
        bonus=bonus,
        rolls=rolls,
        **attack_action_cost(char),
        # "A weapon attack is an attack roll made with a weapon" (Rules
        # Glossary); an Unarmed Strike isn't one.
        weapon_attack=not weapon.is_unarmed_strike,
        delivery=weapon_delivery(weapon),
        weapon=weapon.name,
    )


def weapon_delivery(weapon: AbstractWeapon) -> AttackKind | None:
    """How an attack with the weapon is made: RANGED with a Ranged weapon,
    MELEE with a Melee weapon (an Unarmed Strike is one), and None with a Melee
    weapon that has Thrown, which can make either (the Thrown property: it
    can be thrown to make a ranged attack)."""
    traits = weapon.traits
    if traits.is_ranged:
        return AttackKind.RANGED
    if WeaponProperty.THROWN in traits.properties:
        return None
    if traits.is_melee:
        return AttackKind.MELEE
    return None


def fits(weapon: AbstractWeapon, attack: WeaponAttack, sheet: Character) -> bool:
    """Whether the weapon can be the one used in the casting: a weapon (an
    Unarmed Strike isn't one, unless `attack` says it will do), melee if
    `attack` says so, and one its wielder is proficient with if it says
    that."""
    if weapon.is_unarmed_strike:
        return attack.unarmed
    if attack.melee and weapon.traits.is_ranged:
        return False
    return not attack.proficient or weapon.is_proficient(sheet)


def _ability_modifier(parts: list[BonusPart]) -> int | None:
    """The ability modifier among a roll's bonus parts (the sheet's "Str
    Mod" or "Dex Mod", which comes first); None for a fixed bonus."""
    first = parts[0] if parts else None
    if first is not None and first.from_stats and first.label.endswith(" Mod"):
        return first.value
    return None


def with_weapon_rows(
    option: EffectOption,
    attack: WeaponAttack,
    weapons: list[AbstractWeapon],
    char: dict,
    modifier: int | None,
) -> list[EffectOption]:
    """The rows of a spell's described `option` whose attack is made with a
    weapon (`attack`): one per weapon of char's that fits it (`weapons`, as
    fitting_weapons gives them), "Green-Flame Blade (Longsword)", with
    `modifier` (the spellcasting ability modifier, None if not known) for
    the weapon's ability when `attack` says so; or `option` itself, saying
    what to give, when char has no such weapon (a monster, or nobody yet).
    Either is a weapon attack."""
    if not weapons:
        return [_made_with(option, option.bonus, (), [attack.text])]
    sheet = char["_stat_block"]
    return [_with_weapon(option, attack, weapon, sheet, modifier) for weapon in weapons]


def fitting_weapons(char: dict, attack: WeaponAttack) -> list[AbstractWeapon]:
    """char's weapons that an attack made with a weapon (`attack`) can use;
    none for a combatant without a sheet (a monster, or nobody yet)."""
    sheet = char.get("_stat_block")
    if sheet is None:
        return []
    return [
        weapon
        for weapon in char.get("_weapons_objects") or ()
        if fits(weapon, attack, sheet)
    ]


def after_its_weapon(option: EffectOption) -> bool:
    """Whether option is a row for an attack with the weapon just used
    (Horde Breaker's), which comes after that weapon's attacks only: so
    only after a picked one, whose weapon is known."""
    trigger = option.trigger
    return (
        bool(option.weapon) and trigger is not None and trigger.after == option.weapon
    )


def _with_weapon(
    option: EffectOption,
    attack: WeaponAttack,
    weapon: AbstractWeapon,
    sheet: Character,
    modifier: int | None,
) -> EffectOption:
    """`option` made with `weapon`: its attack bonus and damage."""
    notes = []
    attack_change = damage_change = 0
    if attack.spellcasting and modifier is not None:
        attack_part = _ability_modifier(weapon.get_attack_roll_breakdown(sheet))
        damage_part = _ability_modifier(weapon.get_damage_roll_breakdown(sheet))
        attack_change = 0 if attack_part is None else modifier - attack_part
        damage_change = 0 if damage_part is None else modifier - damage_part
    elif attack.spellcasting:
        notes.append(
            "Use your spellcasting ability modifier for its attack and damage"
            " rolls instead of the weapon's."
        )
    bonus = weapon.calculate_total_attack_roll_bonus_int(sheet) + attack_change
    hit = weapon_rolls(weapon, sheet, damage_change)
    rolls = hit.rolls
    notes += hit.notes
    own = weapon.damage_type.value
    if attack.damage_type is not None and attack.damage_type.value != own:
        notes.append(
            f"Its {own} damage can be {attack.damage_type.value} instead: type"
            " that in."
        )
    made = _made_with(option, bonus, rolls, notes)
    trigger = option.trigger
    if attack.just_used and trigger is not None:
        # The same weapon: only after an attack made with it.
        trigger = attr.evolve(trigger, after=weapon.name)
    return replace(
        made,
        row_name=f"{option.row_name or option.name} ({weapon.name})",
        weapon=weapon.name,
        trigger=trigger,
        # "A weapon attack is an attack roll made with a weapon" (Rules
        # Glossary); an Unarmed Strike isn't one.
        weapon_attack=not weapon.is_unarmed_strike,
        # "Make a melee attack with it" (Booming Blade) is one even with a
        # weapon that could be thrown.
        delivery=AttackKind.MELEE if attack.melee else weapon_delivery(weapon),
    )


def _made_with(
    option: EffectOption,
    bonus: int | None,
    rolls: tuple[DamageRoll, ...],
    notes: list[str],
) -> EffectOption:
    """`option` as a weapon attack with `bonus` and the weapon's `rolls`
    first, then the spell's own damage (a "0" before its cantrip dice left
    off), `notes` before its own."""
    kept = [i for i, roll in enumerate(option.rolls) if not roll.dice.is_zero]
    extra = tuple(option.rolls[i] for i in kept)
    upcast: tuple[Dice | None, ...] = ()
    if option.upcast:
        upcast = (None,) * len(rolls) + tuple(option.upcast[i] for i in kept)
    shown = [c for c in condition_names(option.condition) if c != option.name]
    summary = ["attack" if bonus is None else f"{bonus:+d}"]
    summary += [damage_text(rolls + extra), *shown]
    return replace(
        option,
        summary="  ".join(filter(None, summary)),
        note=" ".join(" ".join(filter(None, (*notes, option.note))).split()),
        bonus=bonus,
        rolls=rolls + extra,
        upcast=upcast,
        weapon_attack=True,
    )
