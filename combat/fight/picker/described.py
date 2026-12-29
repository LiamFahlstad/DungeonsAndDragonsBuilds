"""The picker row of a CombatEffect, for a spell, a feature's use, a
monster's ability or a standard action: exactly what the effect says, and
for what it leaves unset, its source's defaults; with its amounts at the
user's level and the notes on what the form can't hold."""

from collections.abc import Iterable
from dataclasses import dataclass, replace

import attr

from combat.turns import ActionCost
from combat.lasting_effects.active_effects import UntilTurn
from rules.dice import Dice, step_at
from combat_effects.area import CombatArea
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
    TurnEdge,
    TurnOf,
)
from engine.creatures.monster_abilities import AttackDistances

from ..monster_actions import DamageRoll, MonsterAction
from ..saves import (
    CONDITION_JOINER,
    ConditionalRoll,
    EffectOption,
    known_save_dc,
    known_spell_attack_bonus,
    upcast_rolls,
    AmountKind,
    OptionKind,
)
from .costs import FEATURE_ACTION_COSTS
from .row_line import RollNumbers, roll_summary, unknown_number_notes
from .row_notes import effect_notes


def with_modifier(roll: DamageRoll, modifier: int) -> DamageRoll:
    """`roll` with `modifier` added: a roll of no dice becomes the modifier
    alone, never below 0."""
    if roll.dice.is_zero:
        # The modifier alone (Green-Flame Blade's fire before level 5).
        return attr.evolve(roll, dice=Dice(bonus=max(modifier, 0)))
    return attr.evolve(roll, dice=roll.dice + modifier)


def character_level(char: dict) -> int:
    """char's character level, its class levels summed (0 for a stat block
    with none), which a cantrip's dice and a feature's uses go by."""
    return sum((char.get("class_levels") or {}).values())


@dataclass(frozen=True)
class EffectAmounts:
    """What goes in the form's amount box: its parts, what each gains per
    slot level above the spell's (() when nothing does), the amount's kind,
    notes on it for the GM, and the damage only some targets take
    (CombatDamage.when), which the dialog asks about per target."""

    rolls: tuple[DamageRoll, ...] = ()
    upcast: tuple[Dice | None, ...] = ()
    kind: AmountKind = AmountKind.DAMAGE
    notes: tuple[str, ...] = ()
    conditional: tuple[ConditionalRoll, ...] = ()


def described_option(
    char: dict,
    effect: CombatEffect,
    *,
    name: str,
    kind: OptionKind,
    tooltip: str,
    default_dc: int | None = None,
    default_bonus: int | None = None,
    modifier: int | None = None,
    level: int = 0,
    duration_seconds: int | None = None,
    action_cost: ActionCost | None = None,
    concentration: bool = False,
    spell_name: str = "",
    lead: Iterable[str] = (),
    lead_notes: Iterable[str] = (),
    default_area: CombatArea | None = None,
    row_name: str = "",
    slot_level: int | None = None,
    spell_level: int = 0,
    counts_uses: bool = False,
    uses_spent: int = 1,
    feature_name: str = "",
    item_name: str = "",
    monster_action: MonsterAction | None = None,
    is_unavailable: bool = False,
    weapon_attack: bool | None = None,
    cast_at: int | None = None,
    bonus_from_weapon: bool = False,
) -> EffectOption:
    """What a CombatEffect fills in, for a spell, a feature's use or a
    monster's ability: exactly what it says, and for what it leaves unset, its
    source's defaults (`default_dc`, `default_bonus`, `duration_seconds`,
    `action_cost`, `concentration`, `default_area`: its spell's area), then
    char's own known DC and spell attack bonus. `modifier` is the spellcasting ability modifier an amount
    adds (None: not known), `level` the spell's (0: nothing upcasts). `lead`
    goes before its numbers in the row (a feature's uses), `lead_notes` after
    its own notes. The fields from `row_name` to `weapon_attack` go straight
    onto the EffectOption. `cast_at` is the level a stat block casts the
    spell at: its amounts are at that level, with nothing left to upcast.
    `bonus_from_weapon` says each of the row's weapons gives its attack
    bonus, so an unknown one isn't noted."""
    roll = _roll_numbers(char, effect, default_dc, default_bonus)
    char_level = character_level(char)
    amounts = _effect_amounts(effect, level, char_level, modifier)
    if cast_at is not None:
        amounts = _cast_at(amounts, max(cast_at - level, 0))
    conditions = effect.conditions
    first = conditions[0] if conditions else None
    shown_name = effect.name or name
    instances = effect.instances
    count = instances.at(char_level, 0) if instances is not None else 1
    notes = [*_notes(effect, roll, amounts, bonus_from_weapon), *lead_notes]
    line = _line(effect, roll, amounts, tuple(lead), count, (shown_name, name))
    if first is not None and first.duration_seconds is not None:
        duration_seconds = first.duration_seconds
    if effect.action_type is not None:  # NO_ACTION: none
        action_cost = FEATURE_ACTION_COSTS.get(effect.action_type)
    return EffectOption(
        name=shown_name,
        kind=kind,
        summary=line,
        tooltip=tooltip,
        note=" ".join(notes),
        roll=EffectRoll.ATTACK if roll.is_attack else EffectRoll.SAVE,
        ability=roll.ability,
        dc=roll.dc,
        bonus=roll.bonus,
        half_on_save=effect.half_on_success,
        repeat_save=effect.repeat_save,
        rolls=amounts.rolls,
        type_choices=_type_choices(effect),
        conditional=amounts.conditional,
        condition=CONDITION_JOINER.join(c.name for c in conditions),
        duration_seconds=duration_seconds,
        until=_until_turn(first.until) if first is not None else None,
        action_cost=action_cost,
        concentration=effect.holds_concentration(concentration),
        spell_name=spell_name or effect.spell or "",
        upcast=amounts.upcast,
        amount_kind=amounts.kind,
        is_described=True,
        instances=count,
        instances_upcast=(
            instances.upcast if instances is not None and level > 0 else 0
        ),
        badge_modifiers=tuple((c.name, c.modifiers) for c in conditions if c.modifiers),
        condition_untils=_condition_untils(conditions),
        ends_conditions=effect.ends_conditions,
        needs_conditions=effect.needs_conditions,
        targets_self=effect.targets_self,
        target_count=effect.targets.count if effect.targets is not None else None,
        target_upcast=(
            effect.targets.upcast if effect.targets is not None and level > 0 else 0
        ),
        trigger=effect.trigger,
        damage_reduction=effect.damage_reduction,
        drops_to=effect.drops_to,
        regains=effect.regains,
        reroll_save=effect.reroll_save,
        push=effect.push,
        area=effect.area or default_area,
        ignores_cover=effect.ignores_cover,
        gates=effect.gates,
        distances=AttackDistances.stated_by(effect),
        delivery=effect.attack_kind,
        row_name=row_name,
        slot_level=slot_level,
        spell_level=spell_level,
        counts_uses=counts_uses,
        uses_spent=uses_spent,
        feature_name=feature_name,
        item_name=item_name,
        monster_action=monster_action,
        is_unavailable=is_unavailable,
        weapon_attack=weapon_attack,
    )


def _roll_numbers(
    char: dict,
    effect: CombatEffect,
    default_dc: int | None,
    default_bonus: int | None,
) -> RollNumbers:
    """The roll `effect` makes and its numbers: what it says, else its
    source's default, else char's own known save DC or spell attack bonus
    (None when none of them knows it)."""
    ability = effect.save_ability
    if effect.roll == EffectRoll.ATTACK:
        bonus = effect.attack_bonus
        bonus = bonus if bonus is not None else default_bonus
        bonus = bonus if bonus is not None else known_spell_attack_bonus(char)
        return RollNumbers(is_attack=True, ability=ability, bonus=bonus)
    if effect.roll == EffectRoll.SAVE:
        dc = effect.dc if effect.dc is not None else default_dc
        dc = dc if dc is not None else known_save_dc(char)
        return RollNumbers(ability=ability, dc=dc)
    return RollNumbers(ability=ability)


def _notes(
    effect: CombatEffect,
    roll: RollNumbers,
    amounts: EffectAmounts,
    bonus_from_weapon: bool,
) -> list[str]:
    """The row's notes on what the form can't hold, in order: the effect's
    own, a damage type to choose, an unknown DC or attack bonus (not one
    its weapons give: `bonus_from_weapon`), its amounts' and its
    conditions'."""
    notes = effect_notes(effect)
    for damage in effect.damage:
        if damage.damage_type is None:
            choices = ", ".join(choice.value for choice in damage.choices)
            notes.append(f"Its damage is of a type to choose ({choices}): give one.")
    notes += unknown_number_notes(roll, bonus_from_weapon)
    notes += amounts.notes
    notes += _condition_notes(effect.conditions)
    return notes


def _line(
    effect: CombatEffect,
    roll: RollNumbers,
    amounts: EffectAmounts,
    lead: tuple[str, ...],
    count: int,
    own_names: tuple[str, str],
) -> str:
    """The row's line: `lead` (a feature's uses), how many instances it makes
    when `count` is above one, its roll and amount, the conditions it gives
    but a badge of one of its `own_names` (which says nothing more in its
    row), the conditions it ends and its push."""
    parts = list(lead)
    if count > 1:
        noun = effect.instances.noun if effect.instances is not None else ""
        parts.append(f"{count} {noun}s" if noun else f"{count}×")
    condition = CONDITION_JOINER.join(
        c.name for c in effect.conditions if c.name not in own_names
    )
    parts += roll_summary(
        roll, amounts.rolls, amounts.kind, effect.half_on_success, condition
    )
    if effect.ends_conditions:
        parts.append(f"ends {' or '.join(effect.ends_conditions)}")
    if effect.push is not None:
        parts.append(effect.push.text)
    return "  ".join(parts)


def _type_choices(effect: CombatEffect) -> tuple[str, ...]:
    """The damage types to choose from, for the damage of no type of its own,
    once each in the order given."""
    return tuple(
        dict.fromkeys(
            choice.value
            for damage in effect.damage
            if damage.damage_type is None
            for choice in damage.choices
        )
    )


def _condition_untils(
    conditions: tuple[CombatCondition, ...],
) -> tuple[tuple[str, UntilTurn | None], ...]:
    """Each condition's own end, when it has several and the first lasts
    until a turn (EffectOption.condition_untils): the ones that last until a
    turn, or until removed; () otherwise."""
    if len(conditions) < 2 or conditions[0].until is None:
        return ()
    return tuple(
        (c.name, _until_turn(c.until))
        for c in conditions
        if c.until is not None or _lasts_until_removed(c)
    )


def _until_turn(until: tuple[TurnEdge, TurnOf] | None) -> UntilTurn | None:
    """A CombatCondition's `until` pair as the duration a row asks for."""
    return UntilTurn(*until) if until is not None else None


def _lasts_until_removed(condition: CombatCondition) -> bool:
    """It has no duration of its own: it lasts until something ends it (the
    Hide action's Hidden)."""
    return condition.until is None and condition.duration_seconds is None


def _condition_notes(conditions: tuple[CombatCondition, ...]) -> list[str]:
    """What the form can't hold about several conditions: it gives them one
    duration, the first's. One that lasts until a turn, or until removed,
    when the first lasts until a turn keeps its own
    (EffectOption.condition_untils: Patient Defense's Disengage ends with the
    turn, its Dodge at the start of the next; Shrouding Spells' Hidden stays
    after its Dash ends)."""
    first, *others = conditions or (None,)
    if first is None:
        return []
    differ = [
        c.name
        for c in others
        if (c.until, c.duration_seconds) != (first.until, first.duration_seconds)
        and (c.until is None or first.until is None)
        and not (first.until is not None and _lasts_until_removed(c))
    ]
    if not differ:
        return []
    return [
        f"{', '.join(differ)} lasts another time than {first.name}: set it by hand."
    ]


def _effect_amounts(
    effect: CombatEffect, level: int, char_level: int, modifier: int | None
) -> EffectAmounts:
    """What goes in the form's amount box for a described effect: its damage,
    or else its healing or Temporary Hit Points (an amount of "" is the
    user's to type, as Lay on Hands' pool), at the user's character level
    (cantrip dice) and with `modifier` added where it says so. Also what
    each part gains per slot level above `level` (() when nothing does, or
    nothing upcasts), the amount's kind, and a note if the modifier it adds
    isn't known. Damage only some targets take (CombatDamage.when) is kept
    apart, for the dialog to ask about."""
    notes = []
    always = [damage for damage in effect.damage if not damage.when]
    conditional = tuple(
        ConditionalRoll(
            damage.when,
            _damage_roll(damage, char_level, modifier),
            damage.upcast if level > 0 else None,
        )
        for damage in effect.damage
        if damage.when
    )
    if any(damage.add_modifier for damage in effect.damage) and modifier is None:
        notes.append("Add the spellcasting ability modifier to the damage.")
    if always or conditional:
        rolls = tuple(_damage_roll(damage, char_level, modifier) for damage in always)
        upcast = tuple(d.upcast for d in always)
        grows = any(more is not None for more in upcast)
        return EffectAmounts(
            rolls,
            upcast if level > 0 and grows else (),
            AmountKind.DAMAGE,
            tuple(notes),
            conditional,
        )
    for points, kind in (
        (effect.healing, AmountKind.HEALING),
        (effect.temp_hp, AmountKind.TEMP_HP),
    ):
        if points is None:
            continue
        upcast = (points.upcast,) if level > 0 and points.upcast is not None else ()
        if points.dice is None and not (points.add_modifier and modifier is not None):
            if points.add_modifier:
                notes.append(
                    f"Type in the spellcasting ability modifier: it's the whole"
                    f" {kind.lower()}."
                )
            return EffectAmounts(kind=kind, notes=tuple(notes))
        if points.dice is None:
            # The modifier alone (Heroism).
            alone = Dice(bonus=max(modifier or 0, 0))
            return EffectAmounts((DamageRoll(alone, None),), upcast, kind, tuple(notes))
        roll = DamageRoll(points.dice, None)
        if points.add_modifier:
            roll = with_modifier(roll, modifier or 0)
            if modifier is None:
                notes.append(
                    f"Add the spellcasting ability modifier to the {kind.lower()}."
                )
        return EffectAmounts((roll,), upcast, kind, tuple(notes))
    return EffectAmounts(notes=tuple(notes))


def _cast_at(amounts: EffectAmounts, levels_up: int) -> EffectAmounts:
    """`amounts` cast `levels_up` slot levels above the spell's by a stat
    block, which has nothing left to upcast."""
    rolls = upcast_rolls(amounts.rolls, amounts.upcast, levels_up)
    conditional = tuple(
        ConditionalRoll(
            part.when, upcast_rolls((part.roll,), (part.upcast,), levels_up)[0]
        )
        for part in amounts.conditional
    )
    return replace(amounts, rolls=rolls, upcast=(), conditional=conditional)


def _damage_roll(
    damage: CombatDamage, char_level: int, modifier: int | None
) -> DamageRoll:
    """A part of described damage, at the user's character level (a
    cantrip's first die swapped for its step reached), with the modifier
    added if it says so."""
    step = step_at(damage.cantrip, char_level)
    dice = damage.dice if step is None else damage.dice.with_first_die(step)
    damage_type = damage.damage_type.value if damage.damage_type else None
    roll = DamageRoll(dice, damage_type)
    return with_modifier(roll, modifier or 0) if damage.add_modifier else roll
