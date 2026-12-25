"""One simulated fight, turn by turn, played through the fight core
(combat/fight/) with nobody at the table: Initiative rolled and the fight
started, then on each turn a dying creature's Death Saving Throw, or a row
its tactics chose used on its targets, then the turn passed.

Where the core asks the GM something, SimulationAsker answers by fixed,
named policies (the *_POLICY texts, for the report). What the core leaves
for the GM to do by hand (a turn-column button, a trigger offered) isn't
done: it's counted by kind in SimulatedFight.not_simulated. The core rolls
every die with the random module, seeded once by whoever runs the fights;
nothing here rolls or reads a log file."""

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field

from combat.fight.apply import EffectApplied, apply_effect, goes_on_its_user
from combat.fight.damage import DamageSettings
from combat.fight.death_saves import roll_death_save
from combat.fight.fight import Fight, InitiativeTie, RolledTurn, roll_initiative
from combat.fight.health import ALIVE, DYING, death_state
from combat.fight.initiative import initiative_outcomes, rolling_turns, start_fight
from combat.fight.logger import RecordingLogger
from combat.fight.outcome_triggers import collect_outcomes, resolve_outcome_triggers
from combat.fight.picked import picked_effect
from combat.fight.row_user import RowUser
from combat.fight.saves import EffectOption
from combat.fight.step import Step
from combat.fight.summoning import SummonPick
from combat.fight.turn_passing import next_turn
from combat.lasting_effects.firings import HitFiring, TriggerChoice
from combat.turns import Phase

# The window's Settings, as a simulated fight has them: every question the
# core can ask is asked (and SimulationAsker answers it), and the dice the
# window lets the table roll for a monster are rolled here, and so is a
# player's Concentration save, which the window leaves on the card.
SETTINGS = DamageSettings(
    ask_triggers=True,
    ask_concentration_saves=True,
    monsters_roll_concentration=True,
    monsters_roll_turn_dice=True,
    players_roll_concentration=True,
)
# The window's setting skip_dead_turns: a dead creature's turn passes by.
SKIP_DEAD_TURNS = True

TRIGGER_POLICY = "every trigger offered is declined"
SUMMON_POLICY = "a summon spell makes the first creature it offers"
OUT_OF_POLICY = "nothing is used that its user is out of"
TIES_POLICY = (
    "a tie on Initiative goes to the higher Dexterity modifier, then to"
    " whoever is listed first"
)
# SimulationAsker's policies, as a report lists them.
ASKER_POLICIES = (TRIGGER_POLICY, SUMMON_POLICY, OUT_OF_POLICY, TIES_POLICY)


@dataclass
class SimulationAsker:
    """The Asker of a fight with no GM, answering by the *_POLICY rules:
    go_ahead_anyway always says no (OUT_OF_POLICY), and keeps what was
    refused in `refused`, by what it was ("Cast Fireball"); answer_triggers
    declines every firing (TRIGGER_POLICY), kept in `declined` by row name;
    pick_summon takes the first pick (SUMMON_POLICY); order_ties keeps
    each tie in the order asked, which never happens with ask_ties off
    (TIES_POLICY: the core orders it by Dexterity)."""

    refused: Counter[str] = field(default_factory=Counter)
    declined: Counter[str] = field(default_factory=Counter)

    def go_ahead_anyway(self, char: dict, doing: str, missing: list[str]) -> bool:
        self.refused[doing] += 1
        return False

    def answer_triggers(self, firings: list[HitFiring]) -> TriggerChoice:
        for firing in firings:
            self.declined[firing.row.name] += 1
        return TriggerChoice()

    def pick_summon(self, picks: list[SummonPick]) -> SummonPick | None:
        return picks[0]

    def order_ties(self, ties: list[InitiativeTie]) -> list[InitiativeTie] | None:
        return ties


@dataclass
class SimulationHooks(RowUser):
    """The ApplyHooks of a simulated fight: a triggered row is used as the
    Use / Cast dialog would apply it picked and left as it is (RowUser),
    with SETTINGS. Nothing is ever opened in the dialog, since
    SimulationAsker opens none."""

    settings: DamageSettings = SETTINGS

    def edit_trigger(self, firing: HitFiring):
        raise RuntimeError(
            f"{firing.row.name}: a simulated fight opens no Use / Cast dialog"
        )


@dataclass(frozen=True)
class RowUse:
    """What a creature does with its turn: `user` uses its picker row
    `option` (picker/effect_options.py's effect_options) on `targets`."""

    user: dict
    option: EffectOption
    targets: tuple[dict, ...]


@dataclass
class SimulatedFight:
    """One fight being simulated: its Step (the fight, a RecordingLogger,
    a SimulationAsker), its hooks, and what the core left for the GM that
    nobody did, counted by the kind of prompt it was (an Opportunity
    Attack, a kept area's button, a trigger with a turn)."""

    step: Step
    asker: SimulationAsker
    hooks: SimulationHooks
    not_simulated: Counter[type] = field(default_factory=Counter)

    @property
    def fight(self) -> Fight:
        return self.step.fight


# What the creature given (one whose turn it is, and up) uses, chosen once
# the turn's Death Saving Throws are made: a RowUse with it as the user, or
# None to use nothing. Tactics are Choices.
Choice = Callable[[SimulatedFight, dict], RowUse | None]


def new_fight(combatants: list[dict]) -> SimulatedFight:
    """A fight of `combatants` (setup.py's fresh_combatants), not started:
    on the Initiative screen."""
    asker = SimulationAsker()
    step = Step(
        Fight(characters=list(combatants), phase=Phase.INITIATIVE),
        RecordingLogger(),
        asker,
    )
    return SimulatedFight(step, asker, SimulationHooks(step))


def start(sim: SimulatedFight):
    """Everyone rolls Initiative (fight.py's roll_initiative, once for each
    turn initiative.py's rolling_turns lists), the fight starts with the
    turns in order (start_fight, ties by TIES_POLICY), and what rolling
    Initiative triggers is used."""
    fight = sim.fight
    rolled = [
        RolledTurn(unit, roll_initiative(unit[0])) for unit in rolling_turns(fight)
    ]
    start_fight(sim.step, rolled, ask_ties=False)
    resolve_outcome_triggers(
        sim.step, initiative_outcomes(fight), sim.hooks, ask=SETTINGS.ask_triggers
    )
    settle(sim)


def take_turn(sim: SimulatedFight, choose: Choice):
    """The turn that's now is played, then passes: each dying creature in it
    (its initiative group, or the one creature) makes its Death Saving Throw
    (death_saves.py's roll_death_save); then, in turn order, `choose` says
    what each one that is up and still in the turn order uses (a dying
    creature that rolled a 20 is up and acts), which is used (use_row) and
    settled before the next is asked; a ValueError when its answer has
    another creature as the user.
    Then the turn passes, as the GM's Next passes it, unless it passed
    already: one of its creatures left the fight on it (settle)."""
    group = list(sim.fight.current_turn_group())
    for char in group:
        if death_state(char) == DYING:
            roll_death_save(sim.step, char)
    if settle(sim):
        return
    for actor in group:
        if death_state(actor) != ALIVE or not _in_turn_order(sim, actor):
            continue
        use = choose(sim, actor)
        if use is None:
            continue
        if use.user is not actor:
            raise ValueError(
                f"{actor['name']}'s choice has {use.user['name']} as its user"
            )
        use_row(sim, use)
        if settle(sim):
            return
    pass_turn(sim)


def _in_turn_order(sim: SimulatedFight, char: dict) -> bool:
    """Whether char still has a turn: it hasn't left the fight partway
    through its group's."""
    for other in sim.fight.initiative_order:
        if other is char:
            return True
    return False


def use_row(sim: SimulatedFight, use: RowUse) -> EffectApplied | None:
    """use.user uses use.option on use.targets (on use.user alone for a row
    that goes on its user, Second Wind), as picking the row in the Use /
    Cast dialog and applying it unedited would (picked.py's picked_effect,
    apply.py's apply_effect, which pays for it), and what that triggers is
    resolved once it's done. None when it isn't applied: the row needs a
    choice the dialog would ask for (its damage type), or its user is out
    of what it spends (OUT_OF_POLICY). What it leaves is the caller's to
    settle."""
    effect = picked_effect(use.option, sim.hooks.last_save, owner=use.user)
    if effect is None:
        return None
    targets = [use.user] if goes_on_its_user(effect) else list(use.targets)
    with collect_outcomes(sim.step, sim.hooks, ask=SETTINGS.ask_triggers):
        return apply_effect(
            sim.step,
            effect,
            targets,
            source=use.user,
            caster=use.user,
            saved_targets=[],
            hooks=sim.hooks,
            settings=SETTINGS,
        )


def pass_turn(sim: SimulatedFight):
    """The GM's Next (turn_passing.py's next_turn), monsters rolling their
    turn dice here and the dead's turns passed by."""
    next_turn(
        sim.step,
        monsters_roll=SETTINGS.monsters_roll_turn_dice,
        skip_dead=SKIP_DEAD_TURNS,
    )
    settle(sim)


def settle(sim: SimulatedFight) -> bool:
    """Take what the core's last operations left for the window to show,
    and do what of it the window would do to the fight: whoever left on a
    turn that was theirs alone has it passed, then leaves the turn order
    (Fight.remove), as the window's show_step does. Returns whether that
    passed the turn. The prompts a GM would answer by hand are counted in
    not_simulated; the rest (cards to redraw, status lines, saves, who's
    off the screens) only shows."""
    result = sim.step.take_result()
    for char in result.leaving_on_own_turn:
        pass_turn(sim)
        sim.fight.remove(char)
    for prompt in (*result.prompts, *result.turn_prompts):
        sim.not_simulated[type(prompt)] += 1
    return bool(result.leaving_on_own_turn)
