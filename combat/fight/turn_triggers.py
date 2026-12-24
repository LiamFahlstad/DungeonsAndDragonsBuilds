"""What the badges in the fight do by themselves as a turn starts or ends,
Qt-free: the AtTurnStart and AtTurnEnd triggers their modifiers hold
(combat/lasting_effects/triggers.py's turn_firings). Hit Points one gives
with nothing to decide are given here (Heroism's Temporary Hit Points);
anything else is a button in the turn column for the GM. Passing a turn
(the combat window's TurnsMixin._pass_turn) calls turn_triggers for the
turn that ended and the turn that starts."""

from combat.arena.arena import position
from combat.arena.lasting import ACTIVE_SPELLS_KEY, AREA_KEY
from combat.lasting_effects.firings import Firing
from combat.lasting_effects.triggers import turn_firings
from combat_effects.combat_effect import EffectRoll
from combat_effects.modifiers import AtTurnEnd, AtTurnStart

from .cascade import heal_target
from .effects_given import grant_temp_hp
from .fight import Fight
from .health import is_dead
from .picker.trigger_rows import trigger_option
from .saves import AmountKind
from .step import Step


def turn_triggers(
    step: Step,
    turn: list[dict],
    kind: type[AtTurnStart] | type[AtTurnEnd],
    *,
    monsters_roll: bool,
):
    """What the badges in the fight do as the turn of `turn` starts or ends
    (`kind`). A dead target gets nothing, and a trigger its kept area on the
    map answers is left to that area. Hit Points given with nothing to
    decide are a line for the turn column (StepResult.turn_notes); any
    other trigger is a button there (StepResult.turn_prompts).
    `monsters_roll` is the setting monsters_roll_turn_dice: with it on, a
    monster's dice for Hit Points are rolled here."""
    fight = step.fight
    for firing in turn_firings(fight.characters, turn, kind, fight.character_named):
        if is_dead(firing.target):
            continue
        if _kept_area_answers(fight, firing):
            continue  # its area's own button comes when the target is in it
        if firing.is_prompt or not _give_hit_points(
            step, firing, monsters_roll=monsters_roll
        ):
            step.result.turn_prompts.append(firing)


def _kept_area_answers(fight: Fight, firing: Firing) -> bool:
    """Whether a badge's turn trigger (Spirit Guardians' "if it ends its
    turn in the Emanation") is answered by its area on the map instead:
    the badge's caster keeps an area of the badge's name, the map is in
    use and the creature is on it, so the area's own button comes when
    it's in it, and none when it isn't."""
    caster = fight.character_named(firing.caster or firing.bearer["name"])
    if caster is None or not fight.arena_settings.in_use:
        return False
    if position(firing.target) is None:
        return False
    return any(
        entry.get(AREA_KEY) and entry["name"] == firing.badge
        for entry in caster.get(ACTIVE_SPELLS_KEY) or []
    )


def _give_hit_points(step: Step, firing: Firing, *, monsters_roll: bool) -> bool:
    """Give the Hit Points firing's effect gives, if that's all it does (no
    roll, no damage, an amount known), noted for the turn column. Returns
    whether it did. Dice a player rolls (a player's badge), or a monster's
    with `monsters_roll` off, are left to the turn-column button, whose
    dialog takes the total rolled at the table."""
    caster = step.fight.character_named(firing.caster) if firing.caster else None
    option = trigger_option(caster, firing.source, firing.trigger.effect)
    if (
        option is None
        or option.ability is not None
        or option.roll == EffectRoll.ATTACK
        or option.amount_kind not in (AmountKind.HEALING, AmountKind.TEMP_HP)
        or not option.rolls
    ):
        return False
    rolls = option.rolls_at(None)
    at_the_table = caster is None or caster.get("_is_player")
    if not all(roll.dice.is_flat for roll in rolls) and (
        at_the_table or not monsters_roll
    ):
        return False
    amount = sum(roll.dice.roll() for roll in rolls)
    target = firing.target
    if option.amount_kind == AmountKind.TEMP_HP:
        if amount > 0:
            grant_temp_hp(step, target, amount, caster)
            step.show_so_far()
        text = f"{amount} temp HP"
    else:
        heal_target(step, target, amount, caster)
        step.show_so_far()
        text = f"{amount} HP regained"
    step.result.turn_notes.append(f"{firing.badge}: {text} for {target['name']}")
    step.result.change(target)
    return True
