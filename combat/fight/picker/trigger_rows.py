"""The rows combat/lasting_effects/triggers.py asks about, as the picker builds them
(effect_options.triggered_rows): what one does, in a line for the pop-up,
and which of a spell's castings is asked when a feature's row casts it free.
Nothing here imports Qt."""

from dataclasses import replace

from combat.lasting_effects.firings import TriggerRow, Uses
from combat_effects.combat_effect import CombatRegain
from combat_effects.modifiers import ArmorClass, WhenHit
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import Feature

from ..monster_actions import is_spent
from ..new_combatant import max_pact_slots, max_spell_slots
from ..saves import EffectOption, condition_names, AmountKind, OptionKind
from .effect_options import effect_options
from .costs import has_slots
from .feature_rows import (
    counted_uses,
    feature_options,
    feature_uses,
    item_uses,
    row_uses_most,
)
from .row_notes import plus, regain_text
from .spell_rows import spell_named, spell_options
from .weapon_rows import after_its_weapon


def trigger_option(
    char: dict | None, source: str | None, name: str
) -> EffectOption | None:
    """The picker row called `name` for char, among the rows of `source` (a
    spell, or one of char's features): the effect a badge's trigger uses
    (Heroism's "Heroism: Temporary Hit Points"). With no source known, or
    none of that name, every row char has is looked through."""
    who = char if char is not None else {}
    options: list[EffectOption] = []
    if source:
        own = {s.name: s for s in (who.get("_spell_objects") or {}).values()}
        spell = own.get(source) or spell_named(source)
        if spell is not None:
            options = spell_options(spell, who)
        else:
            options = [
                option
                for feature in who.get("_feature_objects") or []
                if feature.name == source
                for option in feature_options(who, feature)
            ]
    found = next((o for o in options if o.name == name), None)
    if found is not None:
        return found
    return next(
        (o for _, rows in effect_options(who) for o in rows if o.name == name), None
    )


def badge_trigger_row(
    caster: dict | None, source: str | None, modifier: WhenHit
) -> TriggerRow | None:
    """The row a badge's WhenHit uses (Armor of Agathys' "Armor of Agathys:
    Cold damage"), as `caster` has it among the rows of `source`
    (trigger_option), cast with the slot the badge was given with
    (`levels_up` above the spell's level, so its upcast counts). None when
    there's no row of that name. It costs nothing: the casting paid."""
    option = trigger_option(caster, source, modifier.effect)
    if option is None:
        return None
    if modifier.levels_up and option.kind == OptionKind.SPELL:
        option = replace(option, slot_level=option.spell_level + modifier.levels_up)
    return TriggerRow(
        name=option.name,
        trigger=CombatTrigger(
            TriggerEvent.HIT_BY,
            optional=False,
            attacks=modifier.attacks,
            when=modifier.when,
            within_ft=modifier.within_ft,
        ),
        conditions=tuple(condition_names(option.condition)),
        what=trigger_row_what(option),
        option=option,
    )


def triggered_rows(char: dict) -> list[TriggerRow]:
    """char's own picker rows that have a trigger (Hill's Tumble), for
    combat/lasting_effects/triggers.py: from its stat-block actions and traits, its
    weapons, its own spells and its features with their extensions, never
    "All spells" or the standard actions, which have none. Each is built as
    the picker builds it, for char as it is now (a Wild Shape form's
    actions, uses spent), so nothing is cached."""
    rows = []
    for _, options in effect_options(char, all_spells=(), standard_actions=False):
        for option in options:
            if option.trigger is None:
                continue
            uses = row_uses(char, option)
            # A feature's row per weapon is asked as itself (Retaliation's
            # Greataxe or Handaxe), counted once a turn as its feature.
            own = option.weapon and option.kind != OptionKind.WEAPON and option.row_name
            rows.append(
                TriggerRow(
                    name=own or option.name,
                    counted_as=option.name if own else "",
                    trigger=option.trigger,
                    conditions=tuple(condition_names(option.condition)),
                    needs_conditions=option.needs_conditions,
                    what=trigger_row_what(option),
                    uses=uses,
                    slots=spell_row_slots(char, option),
                    costs=option.counts_uses or uses is not None,
                    option=option,
                    action=option.action_cost,
                    armor_bonus=sum(
                        modifier.bonus
                        for _, modifiers in option.badge_modifiers
                        for modifier in modifiers
                        if isinstance(modifier, ArmorClass)
                    ),
                    damage_reduction=option.damage_reduction,
                    on_self=option.targets_self,
                    drops_to=option.drops_to,
                    heals=option.amount_kind == AmountKind.HEALING
                    and bool(option.rolls),
                    regainable=sum(regained_uses(char, r) for r in option.regains),
                    regains=bool(option.regains),
                    picked_only=option.kind in (OptionKind.SPELL, OptionKind.WEAPON)
                    or after_its_weapon(option),
                    reroll_save=option.reroll_save,
                )
            )
    return free_castings_first(rows)


def owned_feature(char: dict, name: str) -> Feature | None:
    """char's feature called `name` (one of its extensions too), or None."""
    features = list(char.get("_feature_objects") or [])
    sheet = char.get("_stat_block")
    if sheet is not None:
        features += list(sheet.iter_features_with_extensions())
    return next((f for f in features if f.name == name), None)


def regained_uses(char: dict, regain: CombatRegain) -> int:
    """How many expended uses of char's feature `regain` gives back now:
    every one, or as many as bring it up to `up_to` left (none if it has
    that many). 0 for a feature char doesn't have or doesn't count."""
    feature = owned_feature(char, regain.feature)
    uses = (
        feature_uses(char, feature, char.get("_stat_block"))
        if feature is not None
        else None
    )
    if uses is None:
        return 0
    goal = uses.most if regain.up_to is None else min(regain.up_to, uses.most)
    back = max(goal - uses.left, 0)
    return back if regain.count is None else min(back, regain.count)


def row_uses(char: dict, option: EffectOption) -> Uses | None:
    """The uses left and at most of what char's picker row spends: a
    feature's uses, the consumables carried (a potion's row), or a
    monster's limited action (none left once it's spent). None when it spends nothing counted.
    """
    if option.item_name:
        return item_uses(char, option.item_name)
    if option.kind == OptionKind.FEATURE and option.counts_uses:
        name = option.feature_name or option.name
        feature = owned_feature(char, name)
        if feature is not None:
            uses = feature_uses(char, feature, char.get("_stat_block"))
            if uses is None or option.uses_spent == 1:
                return uses
            # As many uses of the row as its cost allows (2 Focus Points each).
            return Uses(uses.left // option.uses_spent, uses.most // option.uses_spent)
        most = row_uses_most(char, name)  # its own count (Magic Initiate's Shield)
        if most is None:
            return None
        return counted_uses(char, name, most)
    action = option.monster_action
    if action is not None and action.is_limited:
        return Uses(0, 1) if is_spent(char, action) else Uses(1, 1)
    return None


def spell_row_slots(char: dict, option: EffectOption) -> Uses | None:
    """The spell slots and Pact Magic slots of a spell's level or higher
    that can pay for a triggered spell row: how many char has left, and how
    many when rested. None for a row that isn't a cast with a slot (a
    cantrip, part of a cast already counted, a feature's free casting), and
    for a caster with no slots of that level or higher when rested, or whose
    slots aren't tracked (a monster)."""
    if option.kind != OptionKind.SPELL or not option.counts_uses:
        return None
    if option.spell_level == 0 or not has_slots(char):
        return None
    level = option.spell_level
    most = _slots_from(max_spell_slots(char), level) + _slots_from(
        max_pact_slots(char), level
    )
    if most == 0:
        return None
    left = _slots_from(char["spell_slots"], level) + _slots_from(
        char["pact_slots"], level
    )
    return Uses(left, most)


def _slots_from(slots: dict[int, int], level: int) -> int:
    """How many of `slots` (a count by slot level) are of `level` or higher."""
    return sum(count for at, count in slots.items() if at >= level)


def free_castings_first(rows: list[TriggerRow]) -> list[TriggerRow]:
    """rows with one of a spell's castings where a feature's row casts it
    too (Magic Initiate's free Shield): while the free one has a use left,
    it's the one asked; once it's spent, the spell's own, with a slot, and
    the spent one isn't said since the spell is still offered. The
    picker still has both."""

    def option_of(row: TriggerRow) -> EffectOption | None:
        return row.option if isinstance(row.option, EffectOption) else None

    def key(row: TriggerRow, option: EffectOption) -> tuple[str, TriggerEvent]:
        return (option.spell_name or option.name, row.trigger.event)

    def uses_left(row: TriggerRow) -> int | None:
        """A free casting's uses left; None for any other row."""
        option = option_of(row)
        if option is None or option.kind != OptionKind.FEATURE or not option.spell_name:
            return None
        return row.uses.left if row.uses is not None else None

    spells, free_left = set(), set()
    for row in rows:
        option = option_of(row)
        if option is not None and option.kind == OptionKind.SPELL:
            spells.add(key(row, option))
        left = uses_left(row)
        if option is not None and left is not None and left > 0:
            free_left.add(key(row, option))
    kept = []
    for row in rows:
        option = option_of(row)
        if option is not None:
            if option.kind == OptionKind.SPELL and key(row, option) in free_left:
                continue
            if uses_left(row) == 0 and key(row, option) in spells:
                continue
        kept.append(row)
    return kept


def trigger_row_what(option: EffectOption) -> str:
    """What a triggered row does, for its line in the pop-up: "Prone",
    "1d10 Fire", "1d6 Cold, Frost's Chill", "8 Temporary Hit Points",
    "Drops to 1 Hit Point instead"."""
    parts = []
    if option.reroll_save is not None:
        parts.append(f"Rerolls the save{plus(option.reroll_save)}")
    if option.drops_to:
        points = "Hit Point" if option.drops_to == 1 else "Hit Points"
        parts.append(f"Drops to {option.drops_to} {points} instead")
    if option.damage:
        kind = {
            AmountKind.HEALING: " Hit Points",
            AmountKind.TEMP_HP: " Temporary Hit Points",
        }
        parts.append(option.damage + kind.get(option.amount_kind, ""))
    parts += condition_names(option.condition)
    parts += [regain_text(regain) for regain in option.regains]
    return ", ".join(parts)
