"""What the Use / Cast dialog applies for a picker row picked and nothing
edited, with no Qt: for a row a trigger fires (ConditionsMixin._apply_row,
from trigger_answers.py's use_trigger) and a monster's action button. Moved out of
combat/ui/conditions_mixin.py (Notes/active/combat-effects-plan/, step
9.1; the refactor plan's step 5.4 moves the apply path's pieces here).

A row that answers its owner's own hit (`answers`, the AttackOutcome a
trigger fired on, whose attacker is the owner) is used with what that hit
says (step 9.1): a Critical Hit rolls its damage
dice twice (Rules Glossary, Critical Hit: "roll the attack's damage dice
twice"; Sneak Attack, Divine Smite), and a damage type left to choose takes
the type of the weapon the hit was made with (Sneak Attack: "the damage is
the weapon's type"). A row answering a hit on its owner (Fire Shield's
flames, Hellish Rebuke) isn't: the attacker's Critical Hit doubles only the
attacker's own dice.
"""

from dataclasses import replace

import attr

from combat.lasting_effects.active_effects import DurationRequest, ForSeconds
from combat.lasting_effects.outcomes import AttackOutcome, TriggerOutcome
from combat_effects.modifiers import AttackKind

from combat_effects.combat_effect import EffectRoll
from .saves import (
    DEFAULT_SAVE_DC,
    ConditionalDamage,
    CustomEffect,
    EffectOption,
    damage_text,
    read_damage,
    read_hit_points,
    AmountKind,
)

# What a hit made with a weapon's row (True) or an Unarmed Strike's (False)
# is, for its triggers; None: not known.
_ATTACK_KINDS: dict[bool | None, AttackKind | None] = {
    True: AttackKind.WEAPON,
    False: AttackKind.UNARMED,
    None: None,
}


def attack_made_with(effect: CustomEffect) -> dict:
    """What a hit of `effect`'s tells its triggers about the attack
    (AttackOutcome's kind, delivery, row and weapon): a weapon's or an Unarmed
    Strike's, the picker row it was made with (kept on a Times copy, which
    drops the pick), and the weapon (a spell's too: True Strike's)."""
    pick = effect.pick
    return {
        "kind": _ATTACK_KINDS.get(effect.weapon_attack),
        "delivery": pick.delivery if pick is not None else None,
        "row": pick.name if pick is not None else effect.row,
        "weapon": pick.weapon if pick is not None else "",
    }


def option_duration(option: EffectOption) -> DurationRequest | None:
    """How long what a picked row gives lasts, as a CustomEffect says it."""
    if option.until is not None:
        return option.until
    if option.duration_seconds:
        return ForSeconds(option.duration_seconds)
    return None


def _hit_weapon_type(answers: AttackOutcome) -> str | None:
    """The damage type of the attacker's weapon the hit `answers` was made
    with (its weapon, or a row that's the weapon's name), if it was one."""
    row = answers.weapon or answers.row
    if not row:
        return None
    for weapon in answers.attacker.get("_weapons_objects") or ():
        if weapon.name == row:
            return weapon.damage_type.value
    return None


def _typed_like_the_hit(option: EffectOption, answers: AttackOutcome) -> EffectOption:
    """`option` with a damage type left to choose given the hit's weapon's,
    when that's one of its choices (Sneak Attack's Bludgeoning, Piercing or
    Slashing); else it's left to the GM (Divine Fury's Necrotic or Radiant on
    a longsword hit, DI-122)."""
    if not any(roll.damage_type is None for roll in option.rolls):
        return option
    kind = _hit_weapon_type(answers)
    if kind is None or (option.type_choices and kind not in option.type_choices):
        return option
    rolls = tuple(
        attr.evolve(roll, damage_type=kind) if roll.damage_type is None else roll
        for roll in option.rolls
    )
    return replace(option, rolls=rolls)


def picked_effect(
    option: EffectOption,
    last_save: dict,
    answers: TriggerOutcome | None = None,
    owner: dict | None = None,
    ticked: tuple[int, ...] = (),
    target: dict | None = None,
) -> CustomEffect | None:
    """What the Custom Effect dialog applies for `option` picked and nothing
    edited: its roll, damage rolled now (twice over for a Critical Hit),
    conditions, duration and costs. A DC or attack bonus it leaves unset is
    the dialog's last (`last_save`, ConditionsMixin._custom_save). `answers`:
    the hit a fired row of `owner`'s comes with, which counts only if owner
    made it (see the module docstring). `ticked`: the indexes of its
    conditional parts (EffectOption.conditional_at) the GM ticked for
    `target` (the trigger pop-up's boxes: Divine Smite's 1d8 more for a
    Fiend or an Undead), rolled for it alone. None when its damage can't be
    applied as it is (a damage type to choose)."""
    if not isinstance(answers, AttackOutcome) or answers.attacker is not owner:
        answers = None  # not owner's own hit: nothing of it counts here
    option = _typed_like_the_hit(option, answers) if answers is not None else option
    is_attack = option.roll == EffectRoll.ATTACK
    text = option.damage_at(option.slot_level)
    damage: list[tuple[int, str]] = []
    critical: list[tuple[int, str]] = []
    hit_points = 0
    if option.amount_kind == AmountKind.DAMAGE:
        damage, problem = read_damage(text)
        if not problem:
            critical, problem = read_damage(text, critical=True)
    else:
        hit_points, problem = read_hit_points(text, option.amount_kind)
    if problem:
        return None
    is_critical = answers is not None and answers.critical
    if is_critical and critical:
        damage = critical
    conditional = _ticked_conditional(
        option,
        ticked,
        target,
        damage[0][1] if damage else None,
        critical=is_critical,
        is_attack=is_attack,
    )
    if conditional is None:
        return None
    dc = option.dc if option.dc is not None else last_save.get("dc")
    bonus = option.bonus if option.bonus is not None else last_save.get("bonus")
    return CustomEffect(
        name=option.name,
        condition=option.condition,
        duration=option_duration(option),
        damage=damage,
        critical_damage=critical if is_attack else [],
        healing=hit_points if option.amount_kind == AmountKind.HEALING else 0,
        temp_hp=hit_points if option.amount_kind == AmountKind.TEMP_HP else 0,
        slot_level=option.slot_level,
        action_cost=option.action_cost,
        concentration=option.concentration,
        attack_bonus=(bonus or 0) if is_attack else None,
        ability=None if is_attack else option.ability,
        dc=dc if dc is not None else DEFAULT_SAVE_DC,
        half_on_save=option.half_on_save,
        repeat_save=bool(option.repeat_save),
        pick=option,
        weapon_attack=option.weapon_attack,
        push=option.push,
        conditional_damage=conditional,
    )


def _ticked_conditional(
    option: EffectOption,
    ticked: tuple[int, ...],
    target: dict | None,
    main_type: str | None,
    critical: bool,
    is_attack: bool,
) -> tuple[ConditionalDamage, ...] | None:
    """The conditional parts of `option` at its slot level whose indexes
    are `ticked`, for `target` alone, rolled: twice over when `critical`
    (the hit it answers was a Critical Hit), and for an attack row also
    twice over for its own Critical Hit, as form.roll_conditional rolls
    them. A part with no damage type of its own takes `main_type`, the type
    of the option's own damage. None when one can't be rolled."""
    if not ticked:
        return ()
    if target is None:
        raise ValueError("conditional damage ticked with no target to deal it to")
    parts = option.conditional_at(option.slot_level)
    picked = []
    for index in ticked:
        part = parts[index]
        text = damage_text([part.roll])
        damage_type = part.roll.damage_type or main_type
        rolled, problem = read_damage(text, damage_type, critical=critical)
        if problem:
            return None
        doubled: list[tuple[int, str]] = []
        if is_attack:
            doubled, _ = read_damage(text, damage_type, critical=True)
        picked.append(
            ConditionalDamage(
                when=part.when,
                text=text,
                damage_type=part.roll.damage_type,
                target_keys=frozenset({id(target)}),
                damage=tuple(rolled),
                critical_damage=tuple(doubled),
            )
        )
    return tuple(picked)
