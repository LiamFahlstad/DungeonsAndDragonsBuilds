"""The Use / Cast dialog's texts: its rules text pane for a pick, its source
line, and each target's attack and saving throw rows with their tooltips,
worked out from the fight's state. Moved out of use_cast/dialog.py
(Notes/active/combat-ui-refactor-plan.md, step 9b)."""

from html import escape

from combat.arena.ranges import NO_RANGE_CHECK, RangeCheck
from combat.fight.amounts import AmountError
from combat.fight.attack_rolls import (
    SHIELD_OFF,
    armor_bonus,
    cover_bonus,
    has_shield,
    stored_armor,
)
from combat.fight.saves import (
    EffectOption,
    OptionKind,
    rolled_damage,
    save_modifier,
)
from combat.lasting_effects.armor_class import armor_class_notes
from combat.lasting_effects.hits import extra_text, hit_extras
from combat.lasting_effects.modifiers import cover
from combat.lasting_effects.roll_modes import NEUTRAL
from combat.lasting_effects.roll_plans import RollPlan, attack_plan, bonus_reminder
from rules.abilities import Ability

from .form import DICELESS

SUMMARY_COLOR = "#9fb4d0"


def where_from(option: EffectOption) -> str:
    """Where a spell's or feature's pick got its numbers, or "" for an attack
    or a monster's action, whose numbers are its own."""
    if option.kind == OptionKind.SPELL:
        if option.is_described:
            return "Filled in from checked spell data."
        return "Read from its rules text: check the form."
    if option.kind == OptionKind.FEATURE:
        of = ""
        if option.feature_name and option.feature_name != option.name:
            of = f"{escape(option.feature_name, quote=False)}: "
        if option.is_described:
            return f"{of}filled in from the feature's combat data."
        return f"{of}read from its rules text: check the form."
    action = option.monster_action
    if (
        option.kind == OptionKind.MONSTER_ACTION
        and option.is_described
        and action is not None
    ):
        of = ""
        if action.name != option.name:
            of = f"{escape(action.name, quote=False)}: "
        return f"{of}filled in from the stat block's combat data."
    return ""


def option_details(option: EffectOption) -> str:
    """The Custom Effect dialog's rules text pane for a pick: its name, its
    numbers, where its numbers came from, and its rules text."""
    name = escape(option.row_name or option.name, quote=False)
    lines = [f"<p style='margin:0'><b style='color:#c9a84c'>{name}</b></p>"]
    if option.summary:
        summary = escape(option.summary, quote=False)
        lines.append(f"<p style='margin:0;color:{SUMMARY_COLOR}'>{summary}</p>")
    where = where_from(option)
    if where:
        lines.append(f"<p style='margin:0;color:#a0a0b0'><i>{where}</i></p>")
    if option.tooltip:
        text = escape(option.tooltip, quote=False).replace("\n", "<br>")
        lines.append(f"<p style='margin-top:6px'>{text}</p>")
    return "".join(lines)


def source_text(source: dict | None) -> str:
    """The Custom Effect dialog's first line, before its target boxes: the
    source and an arrow to them."""
    if source is None:
        return "<span style='color:#a0a0b0'>No source</span> →"
    who = escape(source["name"], quote=False)
    return f"<span style='color:#c9a84c'>{who}</span> →"


def with_shield(target: dict, wielding: bool | None) -> dict:
    """Target as it is with its Shield wielded or set down (`wielding`, the
    Custom Effect dialog's Shield box), to work its AC out by; target itself
    for None, or one without a Shield."""
    if wielding is None or not has_shield(target):
        return target
    return {**target, SHIELD_OFF: not wielding}


def ignores_cover(pick: EffectOption | None) -> bool:
    """Whether a pick takes Half and Three-Quarters Cover away
    (EffectOption.ignores_cover: Sacred Flame), so only the map's Total
    Cover is left."""
    return pick is not None and pick.ignores_cover


def armor_text(target: dict, wielding: bool | None = None) -> str:
    """What an attack roll against target has to meet: "AC 15", with its
    cover in it ("AC 17 (cover)"), or "AC ?" when that isn't known.
    `wielding`: whether it wields its Shield, None as it is now."""
    target = with_shield(target, wielding)
    armor = stored_armor(target)
    if armor is None:
        return "AC ?"
    armor += armor_bonus(target)
    return f"AC {armor} (cover)" if cover_bonus(target) else f"AC {armor}"


def bonus_notes(plan: RollPlan) -> list[str]:
    """What adds to a roll, for a tooltip: "Bless: +1d4"."""
    return [f"{bonus.label}: {bonus.amount.signed}" for bonus in plan.bonuses]


def attack_text(
    source: dict | None,
    target: dict,
    wielding: bool | None = None,
    distance_ft: int | None = None,
    covered: dict | None = None,
    reach: RangeCheck = NO_RANGE_CHECK,
) -> str:
    """A target's row for an attack roll: what it has to meet, the mode the
    modifiers give it and what they add to it, to roll it that way at the
    table ("AC 15, Advantage", "AC 15, +1d4 to hit"). The extra damage a hit
    on it deals has a row of its own under it (target_roll_rows' extras).
    `wielding`: whether it wields its Shield (armor_text). `distance_ft`:
    how far the source is on the map, which settles Prone's "within 5
    feet" (attack_plan). `covered`: target with the map's cover from the
    source in it (_covered), whose AC it has to meet. `reach`: what the map
    says of its range (Long range's Disadvantage counted, past its reach
    warned about after the rest: "AC 15; past the 5 ft. reach")."""
    plan = attack_plan(
        source,
        target,
        NEUTRAL,
        distance_ft=distance_ft,
        extra=reach.modifiers,
        sight=reach.sight,
    )
    parts = [armor_text(covered or target, wielding)]
    if plan.mode is not NEUTRAL:
        parts.append(plan.mode.value)
    flat, dice = bonus_reminder(plan)
    added = " ".join(p for p in (f"{flat:+d}" if flat else "", dice) if p)
    if added:
        parts.append(f"{added} to hit")
    return "; ".join([", ".join(parts), *short_warnings(reach)])


def short_warnings(reach: RangeCheck) -> list[str]:
    """A range warning as a row says it, without the target's name and
    distance its row already shows: "past the 5 ft. reach"."""
    return [w.split(" away, ", 1)[-1] for w in reach.warnings]


def attack_tooltip(
    source: dict | None,
    target: dict,
    distance_ft: int | None = None,
    cover_text: str = "",
    reach: RangeCheck = NO_RANGE_CHECK,
) -> str:
    """The attack row's tooltip: what changes the AC, with `cover_text`, the
    map's cover from the source ("Half Cover from Barrel at C4: +2 AC and
    DEX saves"), how it's rolled (`reach`: the map's range, counted) and
    what a hit adds."""
    plan = attack_plan(
        source,
        target,
        NEUTRAL,
        distance_ft=distance_ft,
        extra=reach.modifiers,
        sight=reach.sight,
    )
    extras = [f"{label}: {extra_text(m)}" for label, m in hit_extras(source, target)]
    if extras:
        extras.append(
            "Rolled and added to a hit's damage, or typed in its box on this"
            " row if rolled at the table. A damage total typed in has it"
            " already, unless it's typed in its box."
        )
    return "\n".join(
        [
            "What the attack roll has to meet, cover included",
            *([cover_text] if cover_text else []),
            *armor_class_notes(target),
            *plan.notes,
            *reach.notes,
            *reach.warnings,
            *bonus_notes(plan),
            *extras,
        ]
    )


def save_row(target: dict, ability: Ability, plan: RollPlan) -> tuple[str, str]:
    """A target's row for a saving throw made as `plan` says, and its tooltip:
    its bonus with what its modifiers add, and what they do to the roll, to
    roll it that way at the table ("DEX +3, Disadvantage", "DEX +5 (cover)",
    "WIS +1 +1d4", "DEX fails"), and why."""
    why = [plan.auto_fail] if plan.auto_fail else [*plan.notes, *bonus_notes(plan)]
    short = ability.short_name
    tooltip = "\n".join([f"{target['name']}'s {short} saving throw bonus", *why])
    if plan.auto_fail:
        return f"{short} fails", tooltip
    flat, dice = bonus_reminder(plan)
    text = f"{short} {save_modifier(target, ability) + flat:+d}"
    if dice:
        text = f"{text} {dice}"
    if any(bonus.label == cover(target) for bonus in plan.bonuses):
        text = f"{text} (cover)"
    return (text if plan.mode is NEUTRAL else f"{text}, {plan.mode.value}"), tooltip


def damage_preview(text: str, chosen_type: str | None) -> str:
    """The damage typed, for the preview line, with the dropdown's type when
    the text names none. Nothing is rolled."""
    text = text.strip()
    if not text:
        return ""
    try:
        parts = rolled_damage(DICELESS.sub("1", text))
    except AmountError:
        return f"{text} (can't be read)"
    if chosen_type is None or all(damage_type for _, damage_type in parts):
        return text
    return f"{text} {chosen_type}"
