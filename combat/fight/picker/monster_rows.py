"""The picker's rows for a stat block's abilities: the uses written on
each, the spells it casts, the other action it makes or uses, or only the
use it spends (its recharge, uses per day or legendary actions)."""

import re
from collections.abc import Iterable
from dataclasses import dataclass, replace

from model.content.combat_effect import CombatEffect, EffectRoll
from model.content.combat_triggers import TriggerEvent
from model.content.spell import Spell

from ..monster_actions import (
    MonsterAction,
    is_spent,
    legendary_actions_left,
    monster_actions,
)
from ..saves import EffectOption, OptionKind
from .described import described_option
from .spell_rows import spell_named, spell_options


@dataclass(frozen=True)
class Availability:
    """A row's name as the picker shows it, and whether it's greyed out."""

    row_name: str
    unavailable: bool


@dataclass(frozen=True)
class SpellCast:
    """A spell a stat-block ability casts: the level it's cast at if the stat
    block says, and its uses per day if its Spellcasting gives them."""

    spell: Spell
    level: int | None
    per_day: int | None


def _availability(char: dict, action: MonsterAction, name: str) -> Availability:
    """`name` as the row of `action` shows it: greyed out when spent, or
    when a legendary action costs more than are left."""
    spent = action.is_limited and is_spent(char, action)
    left = legendary_actions_left(char)
    if spent:
        return Availability(f"{name} (spent)", True)
    if action.legendary_cost > left:
        return Availability(f"{name} ({left} left)", True)
    return Availability(name, False)


def monster_action_options(
    char: dict, action: MonsterAction, by_name: dict[str, MonsterAction]
) -> list[EffectOption]:
    """The picker's rows for one of char's stat-block abilities: one per
    combat effect written on it; else the spells it casts ("The lich casts
    Fear", "uses Spellcasting to cast Mind Spike (level 3 version)"); else
    the action it's another way to use ("makes one Rend attack", "uses
    Dreadful Glare"), from `by_name` (char's actions by name, recharge and
    cost left off); else what its own text says. Each spends this ability:
    its recharge, its uses per day or its legendary actions."""
    if action.effects:
        return [_described_monster_option(char, action, e) for e in action.effects]
    spells = _spells_it_casts(action)
    if spells:
        return [
            option
            for cast in spells
            for option in _monster_spell_options(char, action, cast)
        ]
    other = action_it_uses(action, by_name)
    if other is not None:
        return [_as_other_action(char, action, other)]
    return [_monster_action_option(char, action)]


def _described_monster_option(
    char: dict, action: MonsterAction, effect: CombatEffect
) -> EffectOption:
    """What one use written on a monster's ability fills in. Its action is the
    stat block's section, which the turn column spends, so none is filled in
    unless the effect says so."""
    shown = _availability(char, action, effect.name or action.name)
    spent: MonsterAction | None = action
    if not effect.spends_use:
        # It spends nothing (Tree Club: Prone, as Tree Club hits): the
        # attack did, so it's there even once that's spent.
        shown, spent = Availability("", False), None
    option = described_option(
        char,
        effect,
        name=action.name,
        kind=OptionKind.MONSTER_ACTION,
        tooltip=action.description,
        row_name=shown.row_name,
        monster_action=spent,
        is_unavailable=shown.unavailable,
    )
    trigger = effect.trigger
    after_events = (TriggerEvent.HIT, TriggerEvent.USES)
    if trigger is None or trigger.event not in after_events or not trigger.after:
        return option
    # A row applied as another of its attacks hits (or after it, hit or
    # miss) says when, not again what: "Tree Club: Prone  on a hit, Large or
    # smaller".
    when = ["on a hit" if trigger.event is TriggerEvent.HIT else "hit or miss"]
    if trigger.largest_target is not None:
        when.append(f"{trigger.largest_target.value} or smaller")
    if trigger.once_per_turn:
        when.append("once per turn")
    if trigger.when:
        when.append(f"if {trigger.when}")
    if effect.roll == EffectRoll.SAVE:
        when.insert(0, option.summary)
    return replace(option, summary=", ".join(when))


def _spells_it_casts(action: MonsterAction) -> list[SpellCast]:
    """Each spell the ability casts (its `casts`) that there is."""
    found = []
    for cast in action.casts:
        spell = spell_named(cast.spell)
        if spell is not None:
            found.append(SpellCast(spell, cast.level, cast.per_day))
    return found


def _monster_spell_options(
    char: dict, action: MonsterAction, cast: SpellCast
) -> list[EffectOption]:
    """Casting a spell as `action`, a row per way to cast it, at the cast's
    level if it's a higher one, with char's spell save DC and attack bonus.
    It spends the action, not a slot or the spell's casting time: the turn
    column counts the stat block's section. Its condition is the spell's
    badge. Its uses per day ("2/Day each") are for the GM to keep count
    of."""
    options = spell_options(cast.spell, char, cast.level or cast.spell.level)
    several = len(_spells_it_casts(action)) > 1 or len(options) > 1
    return [
        _monster_spell_option(char, action, cast, option, several) for option in options
    ]


def _monster_spell_option(
    char: dict,
    action: MonsterAction,
    cast: SpellCast,
    option: EffectOption,
    several: bool,
) -> EffectOption:
    """One row of _monster_spell_options."""
    spell, level, per_day = cast.spell, cast.level, cast.per_day
    name = f"{action.name}: {option.name}" if several else action.name
    shown = _availability(char, action, name)
    at_level = f" at level {level}" if level and level > spell.level else ""
    how_often = f" ({per_day}/Day)" if per_day else ""
    note = f"It casts {spell.name}{at_level}{how_often}." + (
        f" {option.note}" if option.note else ""
    )
    levels_up = max((level or spell.level) - spell.level, 0)
    return replace(
        option,
        name=name,
        kind=OptionKind.MONSTER_ACTION,
        row_name=shown.row_name,
        note=note,
        instances=option.instances_at(spell.level + levels_up),
        instances_upcast=0,
        action_cost=None,
        spell_name=spell.name,
        monster_action=action,
        is_unavailable=shown.unavailable,
    )


# An ability's name without its "(Recharge 5-6)", for its row's name.
_NAME_ALONE = re.compile(r"\s*\(.*")


def actions_by_name(actions: Iterable[MonsterAction]) -> dict[str, MonsterAction]:
    """`actions` by their name alone, in lower case, recharge and cost left
    off. The first of a name wins: a legendary action named after the attack
    it makes ("Molten Strike (Costs 3 Actions)") mustn't stand in for that
    attack, or it finds itself and has nothing to roll."""
    by_name: dict[str, MonsterAction] = {}
    for action in actions:
        by_name.setdefault(_NAME_ALONE.sub("", action.name).lower(), action)
    return by_name


def action_it_uses(
    action: MonsterAction, by_name: dict[str, MonsterAction]
) -> MonsterAction | None:
    """The other action this one makes or uses (its `uses_ability`), when its
    whole point is that (Pounce, Tail Swipe, a lich's Glare), and char has
    it."""
    if action.is_rollable or action.save_ability is not None:
        return None
    other = by_name.get(action.uses_ability.lower())
    if other is not None and other.name != action.name:
        return other
    return None


def _as_other_action(
    char: dict, action: MonsterAction, other: MonsterAction
) -> EffectOption:
    """What `other` fills in, used as `action`, which is what's spent."""
    used = (
        _described_monster_option(char, other, other.effects[0])
        if other.effects
        else _monster_action_option(char, other)
    )
    shown = _availability(char, action, action.name)
    base = _NAME_ALONE.sub("", other.name)
    doing = f"makes one {base} attack" if other.to_hit is not None else f"uses {base}"
    note = f"It {doing}." + (f" {used.note}" if used.note else "")
    if action.moves_first:
        note += " It moves first: move it by hand."
    return replace(
        used,
        name=action.name,
        row_name=shown.row_name,
        note=note,
        tooltip=action.description,
        monster_action=action,
        is_unavailable=shown.unavailable,
    )


def _monster_action_option(char: dict, action: MonsterAction) -> EffectOption:
    """The row of an ability with no combat effects: nothing to fill in
    (Multiattack, a trait-like action), only the use to spend."""
    shown = _availability(char, action, action.name)
    notes = []
    if action.name.startswith("Multiattack"):
        notes.append("Pick each of its attacks in turn.")
    return EffectOption(
        name=action.name,
        kind=OptionKind.MONSTER_ACTION,
        row_name=shown.row_name,
        summary=action.summary,
        tooltip=action.description,
        note=" ".join(notes),
        roll=EffectRoll.SAVE,
        monster_action=action,
        is_unavailable=shown.unavailable,
    )


def rolled_as(char: dict, action: MonsterAction) -> MonsterAction:
    """What the turn column's button for char's `action` rolls: the other
    action it makes or uses, when that's its whole point (a legendary
    "Lightning (Costs 1 Action)", "Guard the Black Tongues": one Lightning
    attack), else itself. Its own use is what's spent."""
    by_name = actions_by_name(a for _, acts in monster_actions(char) for a in acts)
    return action_it_uses(action, by_name) or action
