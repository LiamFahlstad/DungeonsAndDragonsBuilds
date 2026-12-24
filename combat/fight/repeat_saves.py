"""The saves a creature repeats to end a condition on itself, Qt-free
(Notes/active/combat-effects-plan/, step 9.10, saves at other times): its record's
repeat_save (combat/lasting_effects/active_effects.py), rolled at the end of each of
its turns, and also as it takes damage when the record says "on_damage"
(Tasha's Hideous Laughter, with Advantage then). A record with "on_fail" is
saved against once, at the end of the target's next turn, and failing it
gives those conditions (Sleep's Unconscious): the badge that stood for the
effect's conditions stands for them then, so they end with it (waking as it
takes damage, or the caster's Concentration ending).

Passing a turn makes the end-of-turn saves (end_of_turn_saves), and
damage.py's deal_hit the saves damage asks for (repeat_saves_on_damage); a
player's are reminders, rolled at the table."""

from combat.lasting_effects.active_effects import (
    ActiveEffect,
    RepeatSaveRecord,
    drop_repeat_save,
    find_effect,
    link_badge,
    note_origin,
    repeat_saves,
)

from .cascade import add_condition, remove_condition
from .health import is_dead
from .monster_actions import legendary_resistances_left
from rules.abilities import Ability

from .saves import roll_repeat_save
from .step import Step


def ability_name(entry: RepeatSaveRecord) -> str:
    """The full name of a repeat save record's ability ("Wisdom" for "WIS")."""
    return Ability.from_short_name(entry["ability"]).value


def escalates(effect: ActiveEffect) -> bool:
    """Whether failing effect's repeat save gives more (its "on_fail": Sleep):
    a save made once, before what it gave runs out at that turn's end."""
    return bool((effect["repeat_save"] or {}).get("on_fail"))


def reminder(char: dict, effect: ActiveEffect, *, on_damage: bool = False) -> str:
    """What the turn column (or, as it takes damage, the status line) says
    of a save char makes at the table: "Thum: DC 13 Wisdom save to end
    Incapacitated, or Unconscious"."""
    entry = effect["repeat_save"]
    assert entry is not None  # the caller checks
    mode = ""
    if on_damage:
        assert "on_damage" in entry  # only a damage save's record is asked so
        mode = f" with {entry['on_damage']}"
    worse = entry.get("on_fail")
    otherwise = f", or {' and '.join(worse)}" if worse else ""
    return (
        f"{char['name']}: DC {entry['dc']} {ability_name(entry)} save{mode} to end"
        f" {effect['name']}{otherwise}"
    )


def roll_repeat(
    step: Step,
    char: dict,
    effect: ActiveEffect,
    typed: int | None = None,
    *,
    on_damage: bool = False,
) -> tuple[str, int | None]:
    """char's repeat save against `effect`'s record, rolled (`typed`: a
    total kept from before, so an undone turn passed again rolls the same),
    and what comes of it, logged: on a success, the effect's conditions end;
    on a failure, a record with "on_fail" gives those instead, and is done.
    `on_damage`: the save it repeats as it takes damage, with the record's
    mode for that. Returns the line for the turn column and the total
    rolled (None: none was, an automatic result)."""
    condition = effect["name"]
    entry = effect["repeat_save"]
    assert entry is not None  # the caller checks
    ability = ability_name(entry)
    with_auras = step.fight.with_auras(char)  # Aura of Protection
    result = roll_repeat_save(with_auras, effect, typed, on_damage=on_damage)
    rolled = "" if result.total is None else f" (rolled {result.total})"
    note = f" ({result.note})" if result.note else ""
    why = " as it takes damage" if on_damage else ""
    saved = result.success
    if not saved and entry["use_legendary_resistance"]:
        if legendary_resistances_left(char) > 0:
            spend_legendary_resistance(step, char)
            saved = True
    name = char["name"]
    save = f"a DC {entry['dc']} {ability} save{why}"
    if saved:
        ended = [condition, *entry.get("also", ())]
        step.log(
            f"{name} ends {' and '.join(ended)} with {save}{rolled}{note}",
            character=name,
        )
        for each in ended:
            if each in char["conditions"]:
                remove_condition(step, char, each)
        return f"{name} saved{rolled}: {' and '.join(ended)} ends", result.total
    worse = entry.get("on_fail")
    if worse:
        step.log(
            f"{name} fails {save}{rolled}{note}: {' and '.join(worse)}",
            character=name,
        )
        escalate(step, char, effect)
        return f"{name} failed{rolled}: {' and '.join(worse)}", result.total
    step.log(f"{name} fails {save} and keeps {condition}{rolled}{note}", character=name)
    return f"{name} failed{rolled}: still {condition}", result.total


def escalate(step: Step, char: dict, effect: ActiveEffect):
    """char failed `effect`'s one save: it gets the record's "on_fail"
    conditions from the effect's caster, the badges that stood for the
    effect's conditions (Sleep's, for Incapacitated) stand for them too, so
    they end with it, and the save isn't made again."""
    entry = effect["repeat_save"]
    assert entry is not None  # the caller checks
    caster_name = effect.get("caster")
    caster = step.fight.character_named(caster_name) if caster_name else None
    badges = [
        badge
        for badge in (effect["name"], *entry.get("also", ()))
        if (find_effect(char, badge) or {}).get("linked")
    ]
    worse = list(entry.get("on_fail") or ())
    drop_repeat_save(char, effect["name"])
    for condition in worse:
        add_condition(step, char, condition, caster)
        note_origin(char, condition, source=effect.get("source"), caster=caster_name)
    for badge in badges:
        if badge in char["conditions"]:
            link_badge(char, badge, [c for c in worse if c in char["conditions"]])


def spend_legendary_resistance(step: Step, char: dict):
    """char uses one of its Legendary Resistances to succeed instead."""
    left = max(legendary_resistances_left(char) - 1, 0)
    char["legendary_resistances_left"] = left
    step.log(
        f"{char['name']} uses Legendary Resistance ({left} left)",
        character=char["name"],
    )
    step.result.change(char)
    step.result.views = True


def repeat_saves_on_damage(
    step: Step, target: dict, badges: list[str], *, monsters_roll: bool
):
    """The saves target repeats as it took damage, one for each of `badges`
    still on it (Tasha's Hideous Laughter's, with Advantage): a monster
    rolls when `monsters_roll` (the setting monsters_roll_turn_dice), and
    the status line says how it went; a player's, or any with it off, is a
    GM-only log line, to roll at the table."""
    notes = []
    for badge in badges:
        effect = find_effect(target, badge)
        if effect is None or effect["repeat_save"] is None:
            continue  # ended with one before it
        if badge not in target["conditions"]:
            continue
        if target.get("_is_player") or not monsters_roll:
            step.log(
                f"{reminder(target, effect, on_damage=True)} (at the table)",
                character=target["name"],
                public=False,
            )
        else:
            line, _ = roll_repeat(step, target, effect, on_damage=True)
            notes.append(line)
    step.result.add_to_status(notes)


def end_of_turn_saves(
    step: Step, char: dict, *, monsters_roll: bool, escalating: bool = False
):
    """As char's turn ends, the saves that could end a condition on it, each
    a line for the turn column (StepResult.turn_notes). A monster rolls when
    `monsters_roll` (the setting monsters_roll_turn_dice), keeping the roll
    if the turn is undone and passed again; a player rolls at the table, so
    the line reminds them, as it does for a monster with `monsters_roll`
    off. `escalating`: only the saves whose failure gives more (Sleep's),
    made before what they're against runs out at this turn's end;
    otherwise only the others. A dead creature makes none."""
    if is_dead(char):
        return
    for effect in list(repeat_saves(char)):
        condition = effect["name"]
        if condition not in char["conditions"]:
            drop_repeat_save(char, condition)
            continue
        entry = effect["repeat_save"]
        if entry is None or escalates(effect) != escalating:
            continue  # dropped by an earlier save this turn, or not now
        if char.get("_is_player") or not monsters_roll:
            step.result.turn_notes.append(reminder(char, effect))
            continue
        rolls = char.setdefault("_repeat_rolls", {})
        key = (
            step.fight.round_number,
            step.fight.current_turn_idx,
            condition,
            entry["ability"],
        )
        line, rolls[key] = roll_repeat(step, char, effect, rolls.get(key))
        step.result.turn_notes.append(line)
        # Shown as it's rolled: the next save's lines come after its own.
        step.show_so_far()
