"""Passing a turn, Qt-free: what the GM's Next does to the fight.
pass_turn moves on one turn, with everything that ticks, rolls or reminds
the GM as it does; next_turn is the whole Next, passing over the turns of
the dead when asked to and logging whose turn it is then (log_turn_start,
which Previous and the start of the fight log too)."""

from collections.abc import Sequence

from combat.arena.lasting import AreaPrompt
from combat_effects.modifiers import AtTurnEnd, AtTurnStart

from .area_reminders import remind_lasting_areas
from .durations import tick_effect_durations, tick_feature_timers, tick_spell_timers
from .fight import Fight, initiative_units, start_turn
from .repeat_saves import end_of_turn_saves
from .step import Step
from .turn_start import start_monster_turn
from .turn_triggers import turn_triggers


def next_turn(step: Step, *, monsters_roll: bool, skip_dead: bool):
    """The GM's Next: pass the turn (pass_turn) and, with `skip_dead`, go on
    passing while everyone whose turn it is is dead, at most once round the
    order (the whole fight may be), each skipped turn with a GM-only line
    after its pass. Then log whose turn it is (log_turn_start). Each pass is
    given the kept areas' buttons the passes before it offered, so an area
    acts on a creature once in the whole Next. `monsters_roll` is the
    setting monsters_roll_turn_dice."""
    fight = step.fight
    offered: list[AreaPrompt] = []
    for _ in initiative_units(fight.initiative_order):
        offered += pass_turn(step, monsters_roll=monsters_roll, offered=offered)
        if not (skip_dead and fight.turn_is_dead()):
            break
        step.log(
            f"{fight.current_turn_name()}'s turn is skipped: everyone in it is dead",
            public=False,
        )
    log_turn_start(step)


def allow_a_slot_again(fight: Fight):
    """A turn starts, so everyone in the fight can spend a slot on a spell
    again: the rules let a creature spend one on each turn, not only on its
    own (a Fireball on its turn, then a Shield on an enemy's)."""
    for char in fight.characters:
        char.pop("slot_spent_this_turn", None)


def pass_turn(
    step: Step, *, monsters_roll: bool, offered: Sequence[AreaPrompt] = ()
) -> list[AreaPrompt]:
    """Move on one turn, with what passing it does, in this order: everyone
    can spend a slot on a spell again; on a new round its line and the
    feature timers; for each creature whose turn
    starts, its actions back and a monster's turn start; Sleep's second
    save for who ended its turn; the conditions' and spells' timers; the
    other end-of-turn saves; the triggers as the turn ends, then as the new
    one starts; last, the kept areas' reminders. A skipped turn passes like
    any other, so durations stay right.

    Each part is shown as it's done (Step.show_so_far), as if it were an
    operation of its own: a status line one part says is seen before the
    next part's lines clear it, and its cards are redrawn before the next
    part starts. `monsters_roll` is the setting monsters_roll_turn_dice;
    `offered` the kept areas' buttons this Next has offered already.
    Returns the kept areas' buttons this pass offered."""
    fight = step.fight
    ended = fight.current_turn_group()
    new_round = fight.pass_turn()
    allow_a_slot_again(fight)
    if new_round:
        step.log(f"--- Round {fight.round_number} ---", note_turn=False)
        tick_feature_timers(step)
        step.show_so_far()
    # Whose turn it is is read again at each part, after the one before it
    # was shown, as the window read it when each part was its own operation.
    for char in fight.current_turn_group():
        start_turn(char)
        start_monster_turn(step, char, monsters_roll=monsters_roll)
        step.result.change(char)
        step.show_so_far()
    for char in ended:
        # Sleep's second save, before its Incapacitated runs out.
        end_of_turn_saves(step, char, monsters_roll=monsters_roll, escalating=True)
        step.show_so_far()
    tick_effect_durations(step, ended, fight.current_turn_group(), new_round)
    step.show_so_far()
    tick_spell_timers(step, fight.current_turn_group(), new_round)
    step.show_so_far()
    for char in ended:
        end_of_turn_saves(step, char, monsters_roll=monsters_roll)
        step.show_so_far()
    turn_triggers(step, ended, AtTurnEnd, monsters_roll=monsters_roll)
    step.show_so_far()
    turn_triggers(
        step, fight.current_turn_group(), AtTurnStart, monsters_roll=monsters_roll
    )
    step.show_so_far()
    prompts = remind_lasting_areas(
        step, fight.current_turn_group(), ended, offered=offered
    )
    step.show_so_far()
    return prompts


def log_turn_start(step: Step, *, back: bool = False):
    """Log whose turn it is now, once it's theirs ("It's Hanna's turn"),
    or, `back`, that Previous made it theirs again: every turn has a line,
    one in which nothing happened too, so the log shows whose turn it was
    and saves it, and the log feed shows the turn's heading. It's the GM's:
    the players' screen and link show whose turn it is in their own rows,
    which keep a hidden monster's turn from them. Nothing outside the
    fight's turns."""
    name = step.fight.current_turn_name()
    if name is not None:
        text = f"Back to {name}'s turn" if back else f"It's {name}'s turn"
        step.log(text, public=False)
