"""Applying a Use / Cast effect to its targets, Qt-free: what it costs its
caster, then on each target its Hit Points, its attack roll or saving
throw, its damage and conditions; then what holds what it gave (a
Concentration, a kept area) and its push. The combat window's Apply calls
it (ConditionsMixin._apply_effect_to_targets) and draws what it hands
back; anything else that plays a fight can call it the same way.

Its damage is damage.py's deal_hit, what the creatures answer an attack
roll, a hit or a failed save with is trigger_answers.py's, and what its
outcomes trigger is outcome_triggers.py's, and a spell's summon is
summons.py's. A triggered row is applied as the Use / Cast dialog would
apply it picked (apply_row), through the ApplyHooks it's given
(combat/fight/apply_hooks.py), which also open the dialog for a row the GM
edits."""

from dataclasses import dataclass, field, replace

from combat.arena.lasting import AREA_KEY
from combat.lasting_effects.active_effects import longest_seconds
from combat.lasting_effects.outcomes import AttackOutcome, TriggerOutcome, UsesOutcome
from combat.lasting_effects.roll_plans import attack_plan

from .apply_hooks import ApplyHooks
from .attack_rolls import armor_in_use
from .attacks import apply_reduction, resolve_attack_roll
from .cascade import heal_target, remove_condition
from .damage import DamageSettings, deal_hit
from .effect_saves import save_against_effect, save_damage
from .effects_given import (
    give_effect_conditions,
    grant_temp_hp,
    hold_concentration,
    hold_given,
    is_later_step,
    log_area_kept,
    passes_over,
    regain_feature_uses,
    set_shield,
    with_hit_extras,
)
from .health import death_state
from .moves import push_targets
from .outcome_triggers import after_attack, collect_outcomes
from .paying import pay_for_effect
from .picked import attack_made_with, picked_effect
from .picker.pick_ranges import pick_attack_range
from .picker.spell_rows import spell_named
from .resources import effect_lacks
from .saves import CustomEffect, EffectOption, ignores_cover, roll_planned_attack
from .step import Step
from .summoning import cast_level, effect_summoner
from .summons import summon_from_spell
from .trigger_answers import before_attack_roll, before_hit

# How long an area kept with no time of its own lasts: an hour, for the GM
# to end on the card (as a concentration effect with no time does).
LONGEST_AREA = 60 * 60


@dataclass(frozen=True)
class EffectApplied:
    """What applying an effect came to, for its caller to show: each attack
    roll's and save's outcome in turn (True for a hit, or a save made), what
    each attack roll's check said, what its push said, and whether it used
    one of a monster's actions."""

    rolls: tuple[bool, ...]
    attacks: tuple[str, ...]
    pushed: tuple[str, ...]
    used_monster_action: bool


@dataclass(frozen=True)
class RowApplied:
    """What using a picker row came to (apply_row): the effect it was
    applied as, the targets it went on, and what applying it came to (None:
    nothing was, every target being dead)."""

    effect: CustomEffect
    targets: tuple[dict, ...]
    applied: EffectApplied | None


@dataclass
class _OnTarget:
    """What the effect came to on one target: its rolls' outcomes, what its
    attack roll's check said, the conditions it gave, and whether it's
    pushed."""

    rolls: list[bool] = field(default_factory=list)
    attack: str | None = None
    given: list[dict] = field(default_factory=list)
    pushed: bool = False


@dataclass(frozen=True)
class _AttackRolled:
    """An attack roll against one target, checked and answered: whether it
    hits (None when its AC isn't known), whether it's a Critical Hit, what
    the check said, and the damage the target's answers take off."""

    hit: bool | None
    critical: bool
    line: str
    reduction: int


def apply_effect(
    step: Step,
    effect: CustomEffect,
    targets: list[dict],
    *,
    source: dict | None,
    caster: dict | None,
    saved_targets: list[dict],
    hooks: ApplyHooks,
    settings: DamageSettings,
) -> EffectApplied | None:
    """Apply effect to every living one of `targets`: what it costs caster
    (who pays, if anyone), then with an attack roll, source rolls against
    each one's AC: a hit takes it all, a Critical Hit with the dice rolled
    twice over, and a miss takes nothing. With a saving throw, each one
    rolls, and a save halves the damage (or avoids it) and avoids the
    condition. With neither, everyone takes it all, except `saved_targets`,
    who saved by hand and count the same. Healing and Temporary Hit Points
    go to every target first, whatever the roll. `settings`: what the
    damage asks and rolls (damage.py's deal_hit). None when nothing was
    applied (every target is dead, or it wasn't paid for)."""
    # A summon spell lands on nobody, whoever is targeted: it makes its
    # creature once it's paid for.
    summoner = effect_summoner(caster, effect)
    living = [t for t in targets if death_state(t) != "dead"]
    if summoner is not None:
        living = []
    elif not living and effect.area is None:
        step.result.say("Nothing applied: every target is dead.")
        return None
    label = effect.name or effect.condition or "the effect"
    logged_use = False
    # A kept area acting again (from_area) spends nothing: its cast did.
    if caster is not None and not effect.from_area:
        paid = pay_for_effect(step, caster, effect, label)
        if paid is None:
            return None
        logged_use = paid
        if summoner is not None:
            # What the cast said is shown before its creature comes, and the
            # creature before the apply goes on: bringing the views up to
            # date can log (a falling flyer), which clears a line said later.
            step.show_so_far()
            summon_from_spell(step, caster, summoner.name, cast_level(effect))
            step.show_so_far()
    if (
        effect.attack_bonus is not None
        and effect.name
        and source is not None
        and not logged_use
    ):
        # The attack lines stay as the player link reads them (public_log.py).
        step.log(f"{source['name']} uses {effect.name}", character=source["name"])

    rolls: list[bool] = []
    attacks: list[str] = []
    given: list[dict] = []
    # Who its push moves: those its conditions land on.
    to_push: list[dict] = []
    for target in living:
        saved = any(target is s for s in saved_targets)
        on = _apply_to_target(step, effect, target, source, saved, hooks, settings)
        rolls += on.rolls
        if on.attack is not None:
            attacks.append(on.attack)
        given += on.given
        if on.pushed:
            to_push.append(target)

    _after_targets(
        step,
        effect,
        living,
        source,
        caster,
        label,
        given,
        hooks,
        ask=settings.ask_triggers,
    )
    pushed: list[str] = []
    if effect.push is not None and source is not None and to_push:
        pushed = push_targets(step, source, effect.push, to_push, label)
    return EffectApplied(
        tuple(rolls),
        tuple(attacks),
        tuple(pushed),
        logged_use
        and effect.pick is not None
        and effect.pick.monster_action is not None,
    )


def _apply_to_target(
    step: Step,
    effect: CustomEffect,
    target: dict,
    source: dict | None,
    saved: bool,
    hooks: ApplyHooks,
    settings: DamageSettings,
) -> _OnTarget:
    """effect on one living target: its Hit Points, its attack roll or save,
    its damage, what the attack triggers, and the conditions it gives and
    ends. `saved`: target saved by hand (½ Saved)."""
    on = _OnTarget()
    if passes_over(step, target, effect):
        return on
    _give_hit_points(step, effect, target, source)
    # With what only some targets take, if this is one (Divine Smite's 1d8
    # more for a Fiend or an Undead).
    damage = effect.damage + effect.conditional_on(target)
    attack: _AttackRolled | None = None
    if effect.attack_bonus is not None:
        attack = _roll_attack(step, effect, target, source, hooks, settings)
        on.rolls.append(attack.hit is not False)
        on.attack = attack.line
        if attack.hit is False:
            if source is not None:
                after_attack(
                    step,
                    AttackOutcome(
                        source,
                        target,
                        False,
                        **attack_made_with(effect),
                        damage_dealt=0,
                    ),
                    hooks,
                    ask=settings.ask_triggers,
                )
            return on
        saved = False
        damage = _hit_damage(step, effect, target, source, damage, attack)
    if effect.ability is not None:
        saved = save_against_effect(
            step, target, effect, source, hooks, ask=settings.ask_triggers
        )
        on.rolls.append(saved)
    after_save = save_damage(step, target, effect, saved, bool(damage))
    dealt = 0
    if damage and not after_save.avoided:
        critical = attack is not None and attack.critical
        dealt = deal_hit(
            step,
            target,
            damage,
            source,
            check_resistance=effect.count_resistances,
            halved=after_save.halved,
            critical=critical,
            hooks=hooks,
            settings=settings,
        )
        if not any(c is target for c in step.fight.characters):
            return on  # a summon that vanished at 0 HP
    if attack is not None and source is not None:
        # What the hit triggers is asked once the Apply is done.
        after_attack(
            step,
            AttackOutcome(
                source,
                target,
                attack.hit,
                critical=attack.critical,
                **attack_made_with(effect),
                damage_dealt=dealt,
            ),
            hooks,
            ask=settings.ask_triggers,
        )
    if saved:
        return on
    on.pushed = effect.push is not None and target is not source
    # What it ends (Lay on Hands' Poisoned) goes from the same targets its
    # conditions would land on.
    for condition in effect.pick.ends_conditions if effect.pick else ():
        if condition in target["conditions"]:
            remove_condition(step, target, condition, source=source)
    on.given = give_effect_conditions(step, target, effect, source)
    return on


def _give_hit_points(
    step: Step, effect: CustomEffect, target: dict, source: dict | None
):
    """What effect gives target whatever its roll: healing, Temporary Hit
    Points, the feature uses its pick regains, and what its pick drops
    target to instead of 0 (picked late: it comes back up to it)."""
    if effect.healing:
        heal_target(step, target, effect.healing, source)
    if effect.temp_hp:
        grant_temp_hp(step, target, effect.temp_hp, source)
    if effect.pick is not None and effect.pick.regains:
        regain_feature_uses(step, target, effect.pick)
    drops_to = effect.pick.drops_to if effect.pick is not None else 0
    if drops_to and target["hp"] <= 0:
        # Picked late (asked too late, or the setting off): what it would
        # have dropped to instead of 0, it comes back up to.
        heal_target(step, target, drops_to, source)


def _roll_attack(
    step: Step,
    effect: CustomEffect,
    target: dict,
    source: dict | None,
    hooks: ApplyHooks,
    settings: DamageSettings,
) -> _AttackRolled:
    """effect's attack roll against target, rolled here or typed in (the
    dialog's box per target), checked against its AC and answered by the
    creature hit (trigger_answers.py's before_hit)."""
    assert effect.attack_bonus is not None  # the caller checks
    no_partial_cover = ignores_cover(effect.pick)
    # Its Shield wielded or set down first, as the dialog said.
    set_shield(step, target, effect.shields.get(id(target)))
    # The attacker's and the target's conditions count in a roll made here;
    # one typed in gets what it couldn't count.
    typed = effect.typed_attacks.get(id(target))
    if typed is None:
        # What others answer it with before it's rolled (Warding Flare's
        # Disadvantage), counted in the roll.
        before_attack_roll(step, source, target, hooks, ask=settings.ask_triggers)
    # Where the two are on the map settles Prone's "within 5 feet" in the
    # roll, and Paralyzed's Critical Hit.
    feet = step.fight.distance_ft(source, target)
    # Its range too: Long range's Disadvantage counted, past its reach or
    # range warned about (combat/arena/ranges.py).
    reach = step.fight.range_check(
        source, target, pick_attack_range(effect.pick, source)
    )
    plan = attack_plan(
        source,
        target,
        effect.mode,
        typed is not None,
        feet,
        reach.modifiers,
        reach.sight,
    )
    if typed is not None:
        roll, notes = typed, plan.notes
    else:
        roll, notes = roll_planned_attack(effect.attack_bonus, plan)
    notes = (*notes, *reach.notes, *reach.warnings)
    hit, line = resolve_attack_roll(step, target, roll, source, notes, no_partial_cover)
    critical = roll.is_critical or (
        hit is not False and step.fight.critical_against(source, target)
    )
    reduction = 0
    if hit is not False and source is not None:
        # What the target answers the hit with (Shield, Deflect Attacks),
        # before its damage.
        answer = before_hit(
            step,
            AttackOutcome(
                source,
                target,
                hit,
                critical=critical,
                **attack_made_with(effect),
                total=roll.total,
                armor=armor_in_use(
                    step.fight.covered(source, target, None, no_partial_cover)
                ),
            ),
            hooks,
            ask=settings.ask_triggers,
        )
        if not answer.hits:
            hit = False
            line = f"{line}, then a miss"
        reduction = answer.reduction
    return _AttackRolled(hit, critical, line, reduction)


def _hit_damage(
    step: Step,
    effect: CustomEffect,
    target: dict,
    source: dict | None,
    damage: list[tuple[int, str]],
    attack: _AttackRolled,
) -> list[tuple[int, str]]:
    """The damage a hit deals target: a Critical Hit's dice twice, with the
    extra damage that comes with the hit, less what target's answers took
    off it."""
    if attack.critical:
        damage = (effect.critical_damage or effect.damage) + effect.conditional_on(
            target, critical=True
        )
    if damage:
        damage = with_hit_extras(step, source, target, damage, effect, attack.critical)
    if attack.reduction:
        damage = apply_reduction(damage, attack.reduction)
    return damage


def _after_targets(
    step: Step,
    effect: CustomEffect,
    living: list[dict],
    source: dict | None,
    caster: dict | None,
    label: str,
    given: list[dict],
    hooks: ApplyHooks,
    *,
    ask: bool,
):
    """What comes once effect is on its targets: what follows its row of its
    source's, the Concentration or kept area that holds what it gave, and
    the damage type its source dealt last."""
    pick = effect.pick
    if pick is not None and pick.is_described and source is not None:
        # What comes after this row of its source, on each of its targets
        # (USES: Ice Knife's explosion after its shard, hit or miss).
        for target in living:
            if any(target is c for c in step.fight.characters):
                after_attack(
                    step, UsesOutcome(source, target, pick.name), hooks, ask=ask
                )
    if effect.concentration and caster is not None:
        hold_concentration(step, caster, label, effect, given)
    elif effect.area is not None and source is not None:
        hold_area(step, source, label, effect)
    elif effect.from_area or is_later_step(effect):
        hold_given(step, effect, given, caster)
    if effect.damage and source is not None:
        source["_last_damage_type"] = effect.damage[0][1]  # not an extra's


def hold_area(step: Step, holder: dict, label: str, effect: CustomEffect):
    """Keep effect's area on the map with no concentration: an active spell
    of holder's that lasts as long as the spell does (Grease's minute, by
    its pick or its name), else the effect's time (a turn-long one, a round;
    none, an hour), and holds nothing else, so ending it takes only the
    area away (Grease's Prone stays)."""
    record = effect.area
    if record is None:
        return
    pick = effect.pick
    name = (pick.spell_name or pick.name) if pick is not None else effect.name
    spell = spell_named(name) if name else None
    seconds = spell.duration_seconds if spell is not None else None
    if not seconds:
        seconds = longest_seconds(effect.duration)
    seconds = seconds or LONGEST_AREA
    turn = step.fight.current_turn_group()
    holder.setdefault("active_spells", []).append(
        {
            "name": label,
            "time_left": seconds,
            "duration": seconds,
            "concentration": False,
            "applied": [],
            "ticks_on": turn[0]["name"] if turn else None,
            AREA_KEY: record,
        }
    )
    log_area_kept(step, holder, label, record)
    step.result.change(holder)


def goes_on_its_user(effect: CustomEffect) -> bool:
    """Whether effect goes on whoever uses it alone, whoever is targeted
    (Second Wind's row: targets_self)."""
    return effect.pick is not None and effect.pick.targets_self


def show_applied(
    step: Step, effect: CustomEffect, targets: list[dict], applied: EffectApplied
):
    """Leave for whoever shows the step what the end of an Apply shows: the
    targets' cards, the fight state saved, how it went for the turn
    column's result line (applied_summary), the views brought up to date
    when it pushed (the tokens moved) or used a monster's action (its
    button spent), and the attack rolls' and the push's lines on the status
    line, after what was logged."""
    for target in targets:
        step.result.change(target)
    step.result.save_begun = True
    step.result.summary = applied_summary(effect, applied.rolls)
    if applied.pushed or applied.used_monster_action:
        step.result.views = True
        # Bringing the views up to date lands a flyer pushed or knocked
        # Prone, which logs its fall: the attack line comes after it.
        step.show_so_far()
    if applied.attacks or applied.pushed:
        attacks = "; ".join(applied.attacks)
        step.result.say(" ".join(filter(None, [attacks, *applied.pushed])))


def applied_summary(effect: CustomEffect, rolls: tuple[bool, ...]) -> str:
    """How an effect applied went, in a line: its name, its attack rolls'
    hits and misses or its saves made and failed (`rolls`, in turn), its
    damage, healing, Temporary Hit Points, condition and the conditions it
    ends. Each target's roll is in the log."""
    words = [effect.name] if effect.name else []
    if effect.attack_bonus is not None:
        hits = sum(rolls)
        words.append(f"Attack: {hits} hit, {len(rolls) - hits} missed")
    if effect.ability is not None:
        saved = sum(rolls)
        words.append(
            f"DC {effect.dc} {effect.ability.short_name}: {saved} saved,"
            f" {len(rolls) - saved} failed"
        )
    words += [f"{amount} {damage_type}" for amount, damage_type in effect.damage]
    if effect.healing:
        words.append(f"heals {effect.healing}")
    if effect.temp_hp:
        words.append(f"{effect.temp_hp} temp HP")
    if effect.condition:
        words.append(effect.condition)
    if effect.pick is not None and effect.pick.ends_conditions:
        words.append(f"ends {' or '.join(effect.pick.ends_conditions)}")
    return " · ".join(words)


def apply_row(
    step: Step,
    owner: dict,
    target: dict,
    option: EffectOption,
    answers: TriggerOutcome | None,
    ticked: tuple[int, ...],
    *,
    last_save: dict,
    hooks: ApplyHooks,
    settings: DamageSettings,
) -> RowApplied | None:
    """Use owner's picker row `option` on target, as picking it in the Use
    / Cast dialog and applying it as it's filled in would: what it costs (a
    use, logged), its roll, damage and conditions, on owner if it goes on
    its user (Second Wind), and what that triggers, asked about once it's
    applied. A DC or attack bonus the row leaves unset is the dialog's last
    (`last_save`). `answers`: the hit it comes with (a Critical Hit's dice
    twice), `ticked`: its conditional parts the GM ticked for target
    (picked.py's picked_effect). None when it isn't applied: its damage
    type is to be chosen, or owner is out of what it spends (no uses left,
    the action used), which the caller says."""
    effect = picked_effect(
        option, last_save, answers, owner, ticked=ticked, target=target
    )
    if effect is None or any(effect_lacks(step.fight.phase, owner, effect)):
        return None
    if option.note:
        # No dialog shows its note, so what it gives carries it (a grapple's
        # escape DC).
        effect = replace(effect, notes=option.note)
    targets = [owner] if goes_on_its_user(effect) else [target]
    with collect_outcomes(step, hooks, ask=settings.ask_triggers):
        applied = apply_effect(
            step,
            effect,
            targets,
            source=owner,
            caster=owner,
            saved_targets=[],
            hooks=hooks,
            settings=settings,
        )
        if applied is not None:
            show_applied(step, effect, targets, applied)
            # Shown before what it triggers is asked about.
            step.show_so_far()
    return RowApplied(effect, tuple(targets), applied)
