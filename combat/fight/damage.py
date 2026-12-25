"""Damage on a combatant, Qt-free (Notes/active/combat-ui-refactor-plan.md, step
5.3, damage): what its Immunity, Resistance and Vulnerability make of an
amount, and what taking it does to its Hit Points and the fight's
statistics; and one hit dealt, logged, with what it sets off (R45): Bloodied,
falling Unconscious, failed Death Saving Throws at 0 Hit Points, a summon
vanishing, a Concentration save owed. deal_hit is all of one hit: what the
target answers it with first (Stone's Endurance, Relentless Endurance), the
damage, the Concentration save and the saves it repeats, and what it
triggers. Using a triggered row goes through its caller (ApplyHooks)."""

from dataclasses import dataclass, field

from combat.logged_actions import Action
from combat.lasting_effects.active_effects import damage_saves
from combat.lasting_effects.damage_firings import coming_damage_firings, drop_firings
from combat.lasting_effects.defenses import immune_to_damage, resists, vulnerable_to
from combat.lasting_effects.firings import HitFiring, TriggerMode
from combat.lasting_effects.outcomes import (
    BloodiedOutcome,
    ComingDamage,
    DamageOutcome,
    DropOutcome,
    KnockoutOutcome,
    Outcome,
)
from combat.lasting_effects.stats_in_use import hit_point_maximum
from combat.fight.summoning import vanishes_at_zero_hp
from rules.conditions import Condition
from combat_effects.modifiers import EndEvent
from engine.creatures.combatants import DamageTypeEntry

from .apply_hooks import ApplyHooks
from .attacks import answered_reduction, apply_reduction
from .cascade import (
    add_condition,
    apply_bloodied,
    end_when,
    note_health_change,
    remove_condition,
)
from .concentration_saves import ask_concentration_save
from .outcome_triggers import after_attack
from .health import (
    DEAD,
    DEATH_SAVES_TO_END,
    damage_at_zero_hp,
    death_state,
    dies_outright,
)
from .picker.trigger_rows import triggered_rows
from .player_knowledge import note_damage_defense
from .repeat_saves import repeat_saves_on_damage
from .stats import _default_stats, damage_dealt_key, damage_taken_key
from .trigger_answers import answer_firings, use_trigger
from .step import Step
from .death_saves import end_with_death
from .summons import summons_die_with, vanish_at_zero_hp


def damage_type_modifier(target: dict, dmg: int, damage_type: str):
    """Check target's damage immunities/resistances/vulnerabilities against
    damage_type and return (applied_dmg, outcome), outcome being one of
    'immune', 'resisted', 'vulnerable', 'resisted and vulnerable', or None.
    Immunity zeroes the damage; otherwise Resistance halves it (rounded
    down) and then Vulnerability doubles it, so both can apply."""

    def has_type(entries: list[DamageTypeEntry] | None) -> bool:
        return any(damage_type in entry.damage_types for entry in entries or [])

    # A condition or a badge can give these too (Petrified's Resistance
    # to all damage, Stoneskin's, Heroes' Feast's Poison).
    if has_type(target.get("damage_immunities")) or immune_to_damage(
        target, damage_type
    ):
        return 0, "immune"
    resisted = has_type(target.get("damage_resistances")) or resists(
        target, damage_type
    )
    vulnerable = has_type(target.get("damage_vulnerabilities")) or vulnerable_to(
        target, damage_type
    )
    if resisted:
        dmg //= 2
    if vulnerable:
        dmg *= 2
    if resisted and vulnerable:
        return dmg, "resisted and vulnerable"
    if resisted:
        return dmg, "resisted"
    if vulnerable:
        return dmg, "vulnerable"
    return dmg, None


def damage_after_defenses(
    target: dict,
    amount: int,
    damage_type: str,
    check_resistance: bool,
    saved: bool,
) -> int:
    """What one damage type of a hit comes to on target: halved first if it
    saved, then its Immunity, Resistance and Vulnerability."""
    dmg = amount // 2 if saved else amount
    if check_resistance:
        dmg, _ = damage_type_modifier(target, dmg, damage_type)
    return dmg


@dataclass(frozen=True)
class DamageTaken:
    """What taking damage did: the damage, the change to Hit Points and to
    Temporary Hit Points, and whether it took the target to 0 Hit Points."""

    dmg: int
    hp_delta: int
    temp_delta: int
    knockout: bool


def take_damage(
    target: dict, dmg: int, damage_type: str, source: dict | None, floor: int = 0
) -> DamageTaken:
    """target takes `dmg` of `damage_type` (already through its defenses):
    its Temporary Hit Points first, and its Hit Points no lower than `floor`
    (what it drops to instead of 0: Relentless Endurance's 1). The target's
    damage taken and the source's damage dealt count it, and a knockout
    counts for both."""
    pre_hp = target["hp"]
    pre_temp = target["temp_hp"]

    temp_reduction = min(target["temp_hp"], dmg)
    target["temp_hp"] -= temp_reduction
    # Hit Points can't go below 0, nor below what it drops to instead.
    target["hp"] = max(floor, target["hp"] - (dmg - temp_reduction))

    knockout = pre_hp > 0 and target["hp"] <= 0

    target.setdefault("stats", _default_stats())
    target["stats"]["damage_taken"] = target["stats"].get("damage_taken", 0) + dmg
    taken_type_key = damage_taken_key(damage_type)
    target["stats"][taken_type_key] = target["stats"].get(taken_type_key, 0) + dmg
    if knockout:
        target["stats"]["times_downed"] = target["stats"].get("times_downed", 0) + 1

    if source is not None:
        source.setdefault("stats", _default_stats())
        source["stats"]["damage_dealt"] = source["stats"].get("damage_dealt", 0) + dmg
        type_key = damage_dealt_key(damage_type)
        source["stats"][type_key] = source["stats"].get(type_key, 0) + dmg
        if knockout:
            source["stats"]["knockouts"] = source["stats"].get("knockouts", 0) + 1

    return DamageTaken(
        dmg=dmg,
        hp_delta=target["hp"] - pre_hp,
        temp_delta=target["temp_hp"] - pre_temp,
        knockout=knockout,
    )


# ---- Dealing it, and what that sets off ----


@dataclass
class DamageDealt:
    """What deal_damage leaves deal_hit to finish, in its order: the
    damage taken (after Resistance and Immunity), whether that's owed a
    Concentration save (concentration_saves.py asks it), and
    what the hit triggers, fired after that (DamageOutcome, KnockoutOutcome,
    then bloodied_outcomes', judged once the save is settled)."""

    taken: int
    # Whether the target was Bloodied before the hit.
    was_bloodied: bool
    concentration_save: bool = False
    outcomes: list[Outcome] = field(default_factory=list)
    # The badges whose save it repeats as it takes damage (their record's
    # "on_damage": Tasha's Hideous Laughter), which deal_hit rolls or
    # reminds of after the Concentration save (plan step 9.10).
    damage_saves: list[str] = field(default_factory=list)


def deal_damage(
    step: Step,
    target: dict,
    parts: list[tuple[int, str]],
    source: dict | None,
    check_resistance: bool,
    saved: bool,
    *,
    critical: bool,
    state_before: str,
    drops_to: int,
    ask_concentration: bool,
) -> DamageDealt:
    """One hit on target, of each (amount, damage type) in parts, and what
    the hit does to it: falling Unconscious, or dying outright when the
    damage past 0 is at least its Hit Point maximum, a Concentration save owed,
    failed Death Saving Throws if it was at 0 Hit Points already
    (`state_before`, its death state before the hit: two if the hit is
    `critical`, see take_damage_at_zero_hp). It drops to no fewer than
    `drops_to` Hit Points, what deal_hit asked it drops to instead of 0
    (drops_to_instead: Relentless Endurance); if that's above
    0, the hit leaves it there, and it isn't knocked out."""
    taken = 0
    knockout = False
    was_bloodied = "Bloodied" in target.get("conditions", [])
    hp_before, temp_hp_before = target["hp"], target["temp_hp"]
    for amount, damage_type in parts:
        dmg, downed = damage_target(
            step,
            target,
            amount,
            damage_type,
            source,
            check_resistance,
            saved,
            floor=drops_to,
        )
        taken += dmg
        knockout = knockout or downed
    if drops_to:
        points = "Hit Point" if drops_to == 1 else "Hit Points"
        step.log(
            f"{target['name']} drops to {target['hp']} {points} instead of 0",
            character=target["name"],
        )
    if taken > 0 and state_before in ("dying", "stabilized"):
        take_damage_at_zero_hp(step, target, taken, critical)
    note_health_change(step, target)
    if taken > 0:
        # Badges that end as their bearer takes damage (Sleep), is left
        # without Temporary Hit Points (Armor of Agathys) or deals damage
        # (Invisibility): plan step 9.6.
        end_when(step, target, EndEvent.TAKES_DAMAGE)
        if not target.get("temp_hp"):
            end_when(step, target, EndEvent.NO_TEMP_HP)
        if source is not None and source is not target:
            end_when(step, source, EndEvent.DEALS_DAMAGE)
    # A summon whose spec says so vanishes at 0 HP (a drake), once
    # what it was concentrating on has ended.
    vanishes = knockout and vanishes_at_zero_hp(target)
    if knockout and not vanishes:
        left_over = max(taken - temp_hp_before, 0) - hp_before
        die_outright(step, target, left_over)

    # A creature that makes Death Saving Throws falls Unconscious at
    # 0 HP (which also ends its Concentration); any other one dies.
    if knockout and not vanishes and death_state(target) != "dead":
        add_condition(step, target, Condition.UNCONSCIOUS.value)

    dealt = DamageDealt(taken, was_bloodied)
    if taken > 0 and death_state(target) != "dead":
        dealt.damage_saves = [effect["name"] for effect in damage_saves(target)]
    if "Concentrating" in target.get("conditions", []):
        if knockout:
            remove_condition(step, target, "Concentrating", source=target)
        elif taken > 0 and ask_concentration:
            # Only damage taken forces a save (damage soaked by
            # temporary HP still counts); 0 after immunity doesn't.
            dealt.concentration_save = True
    if vanishes:
        vanish_at_zero_hp(step, target)
    if source is not None and source is not target and taken > 0:
        # What the one damaged answers it with (Hellish Rebuke), asked
        # with the rest of the Apply's triggers.
        dealt.outcomes.append(DamageOutcome(source, target, taken))
    if source is not None and source is not target and knockout:
        # What the one that did it gets for it (Dark One's Blessing).
        dealt.outcomes.append(KnockoutOutcome(source, target))
    return dealt


def bloodied_outcomes(
    dealt: DamageDealt, target: dict, source: dict | None
) -> list[Outcome]:
    """What the one the hit left Bloodied does then (Harvest Undead).
    deal_hit asks it after the hit's Concentration save, as that save, lost,
    can take a badge's Hit Point maximum off, and Bloodied with it."""
    if (
        not dealt.was_bloodied
        and target["hp"] > 0
        and "Bloodied" in target.get("conditions", [])
    ):
        return [BloodiedOutcome(target, source)]
    return []


# ---- One hit, with what it asks first and what it sets off ----


@dataclass(frozen=True)
class DamageSettings:
    """What the GM has chosen to be asked, and what rolled here, as a
    creature takes damage: the combat window's Settings of these names. A
    caller with no GM gives its own."""

    # What a creature answers damage with (Stone's Endurance, Relentless
    # Endurance) is asked now; off, each is a turn-column button instead
    # (StepResult.prompts), and the damage is dealt as it is.
    ask_triggers: bool
    # Damage taken while concentrating asks for a Concentration save.
    ask_concentration_saves: bool
    # A monster's Concentration save is rolled here, not on its card.
    monsters_roll_concentration: bool
    # A monster rolls here the saves it repeats as it takes damage; off,
    # each is a reminder, rolled at the table.
    monsters_roll_turn_dice: bool
    # A player's Concentration save is rolled here too, not on its card: for
    # a fight with no table to roll it (the window has no such setting).
    players_roll_concentration: bool = False


def deal_hit(
    step: Step,
    target: dict,
    parts: list[tuple[int, str]],
    source: dict | None,
    *,
    check_resistance: bool,
    halved: bool,
    critical: bool,
    hooks: ApplyHooks,
    settings: DamageSettings,
) -> int:
    """One hit on target (or the damage of a save made for half: `halved`)
    of each (amount, damage type) in parts, with all it sets off, in order:
    what target answers the damage with first (answer_coming_damage: Absorb
    Elements' Resistance, Stone's Endurance), what it can drop to instead
    of 0 (drops_to_instead: Relentless Endurance), the damage itself
    (deal_damage, its Resistances and the like counted if
    `check_resistance`; `critical` fails two Death Saving Throws at 0 Hit
    Points), the Concentration save it owes, the saves it repeats as it
    takes damage, and what the hit triggers (outcome_triggers.py's
    after_attack: Hellish Rebuke, Harvest Undead). What its answers spent
    or couldn't use is added to the status line at the end. Returns the
    damage it took, after Resistance and Immunity."""
    state_before = death_state(target)
    parts, notes = answer_coming_damage(
        step,
        target,
        parts,
        source,
        check_resistance=check_resistance,
        halved=halved,
        hooks=hooks,
        ask=settings.ask_triggers,
    )
    if not parts:  # all taken off (Stone's Endurance)
        step.result.add_to_status(notes)
        return 0
    drops_to, drop_notes = drops_to_instead(
        step,
        target,
        parts,
        source,
        check_resistance=check_resistance,
        halved=halved,
        hooks=hooks,
        ask=settings.ask_triggers,
    )
    notes += drop_notes
    dealt = deal_damage(
        step,
        target,
        parts,
        source,
        check_resistance,
        halved,
        critical=critical,
        state_before=state_before,
        drops_to=drops_to,
        ask_concentration=settings.ask_concentration_saves,
    )
    if dealt.concentration_save:
        ask_concentration_save(
            step,
            target,
            dealt.taken,
            monsters_roll=settings.monsters_roll_concentration,
            players_roll=settings.players_roll_concentration,
        )
    repeat_saves_on_damage(
        step, target, dealt.damage_saves, monsters_roll=settings.monsters_roll_turn_dice
    )
    for outcome in (*dealt.outcomes, *bloodied_outcomes(dealt, target, source)):
        after_attack(step, outcome, hooks, ask=settings.ask_triggers)
    # After the damage, whose log lines cleared the status line.
    step.result.add_to_status(notes)
    return dealt.taken


def answer_coming_damage(
    step: Step,
    target: dict,
    parts: list[tuple[int, str]],
    source: dict | None,
    *,
    check_resistance: bool,
    halved: bool,
    hooks: ApplyHooks,
    ask: bool,
) -> tuple[list[tuple[int, str]], list[str]]:
    """What target answers `parts` with before they're dealt
    (WOULD_TAKE_DAMAGE, damage_firings.py), before Resistance counts: what
    a row gives (Absorb Elements' Resistance) counts against this damage,
    and what it rolls (Stone's Endurance's 1d12 + Constitution) comes off
    it. A row used by itself is applied (trigger_answers.py's use_trigger),
    the rest asked (answer_firings); when `ask` is off (the setting ask_triggers),
    each is a turn-column button instead, and the damage is dealt as it is.
    Returns the damage left and what the status line should say once it's
    dealt."""
    coming = [  # halved if it saved, leaving out what it's immune to
        (amount // 2 if halved else amount, kind or "")
        for amount, kind in parts
        if damage_after_defenses(target, amount, kind, check_resistance, halved)
    ]
    outcome = ComingDamage(
        target,
        source,
        sum(amount for amount, _ in coming),
        tuple(dict.fromkeys(kind for _, kind in coming)),
    )
    found, spent = coming_damage_firings(
        outcome, triggered_rows, is_dead=lambda char: death_state(char) == DEAD
    )
    if not found:
        return parts, []
    if not ask:
        step.result.prompts.extend(found)
        return parts, []
    notes = list(spent)
    answered: list[tuple[HitFiring, int | None]] = []
    for firing in found:
        if firing.mode is TriggerMode.AUTO and use_trigger(step, firing, notes, hooks):
            answered.append((firing, None))
    asks = [firing for firing in found if firing.mode is TriggerMode.ASK]
    if asks:
        answered += answer_firings(step, asks, notes, hooks)
    reduction = answered_reduction(step, target, answered)
    return apply_reduction(parts, reduction), notes


def drops_to_instead(
    step: Step,
    target: dict,
    parts: list[tuple[int, str]],
    source: dict | None,
    *,
    check_resistance: bool,
    halved: bool,
    hooks: ApplyHooks,
    ask: bool,
) -> tuple[int, list[str]]:
    """The Hit Points target drops to instead of 0, if `parts` would drop
    it there and it uses something that says so (DROPS_TO_ZERO: Relentless
    Endurance's 1), before any of the damage is dealt: applied by itself
    when there's nothing to decide (use_trigger), otherwise asked
    (answer_firings). 0 when nothing is used. When `ask` is off (the
    setting ask_triggers), what would be asked is a turn-column button
    instead (picked late, it brings target back up), and target drops.
    Also what the status line should say of it once the damage is dealt
    ("Relentless Endurance: no uses left")."""
    if target["hp"] <= 0:
        return 0, []
    damage = sum(
        damage_after_defenses(target, amount, kind, check_resistance, halved)
        for amount, kind in parts
    )
    past_temp = damage - min(target.get("temp_hp", 0), damage)
    if past_temp < target["hp"]:
        return 0, []
    found, spent = drop_firings(
        DropOutcome(target, source, damage, past_temp - target["hp"]),
        triggered_rows,
        maximum=hit_point_maximum(target),
    )
    notes = list(spent)
    if not found:
        return 0, notes
    used = []
    for firing in found:
        if firing.mode is TriggerMode.AUTO and use_trigger(step, firing, notes, hooks):
            used.append(firing)
    asks = [firing for firing in found if firing.mode is TriggerMode.ASK]
    if asks and not ask:
        step.result.prompts.extend(asks)
    elif asks and not used:
        used += [firing for firing, _ in answer_firings(step, asks, notes, hooks)]
    return max((firing.row.drops_to for firing in used), default=0), notes


def damage_target(
    step: Step,
    target: dict,
    amount: int,
    damage_type: str,
    source: dict | None,
    check_resistance: bool,
    saved: bool,
    floor: int = 0,
) -> tuple[int, bool]:
    """Deal one damage type to target, halved first if it saved, leaving
    it no fewer Hit Points than `floor` (what it drops to instead of 0:
    Relentless Endurance's 1, Relentless Rage's twice the Barbarian's
    level, even if that's more). Returns (the damage dealt, whether it
    took target to 0 HP)."""
    source_name = source["name"] if source is not None else None
    dmg = amount // 2 if saved else amount
    outcome = None
    if check_resistance:
        dmg, outcome = damage_type_modifier(target, dmg, damage_type)
    defense = outcome
    if saved:
        outcome = f"saved, {outcome}" if outcome else "saved"

    taken = take_damage(target, dmg, damage_type, source, floor)
    knockout = taken.knockout
    damage_value = {
        "hp_delta": taken.hp_delta,
        "temp_delta": taken.temp_delta,
        "dmg": dmg,
        "damage_type": damage_type,
        "source_name": source_name,
        "target_name": target["name"],
        "knockout": knockout,
        "outcome": outcome,
    }
    source_suffix = f" from {source_name}" if source_name else ""
    outcome_suffix = f" ({outcome})" if outcome else ""
    readable = step.log(
        f"{target['name']} takes {dmg} {damage_type} damage{source_suffix}{outcome_suffix}",
        character=target["name"],
        action=Action.DAMAGE,
        value=damage_value,
    )
    if readable:
        note_damage_defense(target, damage_type, defense)

    # Auto-apply bloodied condition, attributed to whoever dealt the damage
    apply_bloodied(step, target, source=source)

    step.result.change(target)
    return dmg, knockout


def die_outright(step: Step, char: dict, left_over: int):
    """char has just dropped to 0 Hit Points with `left_over` damage past 0:
    if that is at least its Hit Point maximum it dies instead of dying (2024
    rules, Instant Death). It's logged as a killing hit at 0 Hit Points is
    (take_damage_at_zero_hp), so the replay counts it the same way."""
    if not dies_outright(char, left_over):
        return
    name = char["name"]
    step.log(
        f"{name} dies: {left_over} damage past 0 HP is at least their"
        " Hit Point maximum",
        character=name,
        action=Action.DEATH_SAVE_FAIL,
        value={
            "newly_dead": True,
            "failures": DEATH_SAVES_TO_END,
            "ends_stable": False,
            "massive": True,
            "target_name": name,
        },
    )
    summons_die_with(step, char)


def take_damage_at_zero_hp(step: Step, char: dict, damage: int, critical: bool):
    """Char, dying or Stable at 0 Hit Points, took `damage` (2024 rules,
    Damage at 0 Hit Points): one failed Death Saving Throw, two from a
    Critical Hit, and death if it's at least char's Hit Point maximum.
    A Stable creature stops being Stable: its saves start over (they
    were reset as it became Stable) with these failures."""
    hit = damage_at_zero_hp(char, damage, critical)
    failures, massive = hit.failures, hit.massive
    ends_stable, newly_dead = hit.ends_stable, hit.newly_dead
    name = char["name"]
    if massive:
        text = (
            f"{name} dies: {damage} damage at 0 HP is at least their"
            " Hit Point maximum"
        )
    else:
        saves = "2 death saves" if failures == 2 else "a death save"
        crit = " (Critical Hit)" if critical else ""
        stable = ", no longer Stable" if ends_stable else ""
        text = (
            f"{name} fails {saves} from damage at 0 HP{crit}{stable}"
            f" ({char['death_saves_fail']}/3 fails)"
        )
        if newly_dead:
            text += " and dies"
    step.log(
        text,
        character=name,
        action=Action.DEATH_SAVE_FAIL,
        # A dict, unlike a rolled save's newly_dead, for the replay
        # (combat/fight/log.py's apply_replay_action) to do the same.
        value={
            "newly_dead": newly_dead,
            "failures": failures,
            "ends_stable": ends_stable,
            "massive": massive,
            "target_name": name,
        },
    )
    if newly_dead:
        end_with_death(step, char)
