"""Running one of the fight's Qt-free operations from the combat window
(Notes/active/combat-ui-refactor-plan.md, R34): give it a Step with the window's
Logger and Asker, then show the StepResult it filled in (combat/fight/step.py).

The window's methods of the operations' names (ConditionsMixin's
_add_condition_to, ...) are wrappers that do just this, so the tests and the
rest of the window call them as before."""

from collections.abc import Callable
from typing import Concatenate, ParamSpec, TypeVar

from combat.turns import ActionCost
from combat.arena.lasting import AreaPrompt
from combat.lasting_effects.firings import HitFiring, OpportunityAttack
from combat.fight.step import AreaEntered, Step, StepResult, StatusNotes, status_with

from .state import CombatWindowState

P = ParamSpec("P")
R = TypeVar("R")


def run_step(
    app: CombatWindowState,
    operation: Callable[Concatenate[Step, P], R],
    *args: P.args,
    **kwargs: P.kwargs,
) -> R:
    """operation(step, *args, **kwargs) on app's fight, then what it left
    for the window shown (show_step). Returns what the operation returns."""
    step = window_step(app)
    value = operation(step, *args, **kwargs)
    show_step(app, step.result)
    return value


def window_step(app: CombatWindowState) -> Step:
    """A Step on app's fight with the window's Logger and Asker, which shows
    what it has so far when asked to (Step.show_so_far): before a pop-up,
    so the cards and the status line are up to date behind it. Every one
    shares the window's OutcomeCollector, so what one of the window's
    operations collects (_one_trigger_prompt) gathers the outcomes of the
    Steps inside it."""

    def shows(result: StepResult) -> str:
        show_step(app, result)
        return app._status_label.text()

    return Step(
        app.fight,
        app.logger,
        app.asker,
        shows=shows,
        collector=app._outcome_collector,
    )


def show_step(app: CombatWindowState, result: StepResult):
    """Redraw the cards of who changed, add the turn-column buttons a move
    came to, say the status, take away a spent Reaction's Opportunity
    Attack buttons (arena step 23), save the fight state and bring the views
    up to date, as the operation asked. Whoever left on a turn that was
    theirs alone has it passed first, as Next passes it (inside the
    operation's undo step), and leaves the fight after. Whoever joined
    before the fight with an initiative of their own gets a row on the
    initiative screen."""
    for char in result.leaving_on_own_turn:
        app._advance_turn()
        app.fight.remove(char)
    for char in result.removed:
        app._forget_removed(char)
    for char in result.initiative_rows:
        app._add_initiative_row([char])
    if result.initiative_rows:
        app._check_start_button()
    if result.all_cards:
        app._rebuild_cards()
    else:
        for char in result.changed:
            app._rebuild_card(char)
    _offer_prompts(app, result.prompts)
    app._turn_start_notes.extend(result.turn_notes)
    app._turn_start_prompts.extend(result.turn_prompts)
    for line in result.status:
        if isinstance(line, StatusNotes):
            app._show_status(status_with(app._status_label.text(), line.notes))
        else:
            app._show_status(line.text)
    for char, action_type in result.spent:
        if action_type != ActionCost.REACTION:
            continue
        left = tuple(
            p
            for p in app._hit_prompts
            if not (isinstance(p, OpportunityAttack) and p.attacker is char)
        )
        if len(left) != len(app._hit_prompts):
            app._hit_prompts = left
            app._refresh_turn_prompts()
    if result.spent:
        app._refresh_selected_card()
    if result.summary is not None:
        app._action_result_label.setText(result.summary)
        app._action_result_label.setToolTip("")
    if result.save:
        app._write_log(app._read_log())
    elif result.save_begun:
        app._save_fight_state()
    if result.turn:
        app._refresh_turn()
    if result.views:
        app._refresh_views()


def _offer_prompts(
    app: CombatWindowState,
    prompts: list[OpportunityAttack | AreaEntered | HitFiring],
):
    """Add the turn-column buttons an operation came to, in order: an
    Opportunity Attack unless the same attacker, mover and kind has one
    already (one button however often it walks), a kept area's button for
    whoever entered it, when its rules act then (ArenaMixin's
    _area_entered), and a trigger offered instead of asked."""
    buttons = False
    for prompt in prompts:
        if isinstance(prompt, AreaEntered):
            app._area_entered(prompt.who, prompt.area, prompt.when)
            continue
        buttons = True
        if isinstance(prompt, HitFiring):
            app._hit_prompts = (*app._hit_prompts, prompt)
        elif not any(_same_attack(prompt, p) for p in app._hit_prompts):
            app._hit_prompts = (*app._hit_prompts, prompt)
    if buttons:
        app._refresh_turn_prompts()


def _same_attack(
    attack: OpportunityAttack, prompt: HitFiring | OpportunityAttack | AreaPrompt
) -> bool:
    """Whether `prompt` is a button for the same attacker on the same mover,
    of the same kind (an Opportunity Attack or a Reactive Strike)."""
    return (
        isinstance(prompt, OpportunityAttack)
        and prompt.attacker is attack.attacker
        and prompt.target is attack.target
        and prompt.name == attack.name
    )
