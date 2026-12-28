"""Batches of simulated fights of one encounter (setup.py's FightSetup), each
played to its end through turn.py with a new HealThenWeakest tactic, and
their Report: who won, who died or dropped to 0 Hit Points, how many rounds
the fights took, and what the simulation didn't do.

random is seeded once, at the start of a batch, so the same seed plays the
same fights. Nothing here rolls a die; the core does, as each row is used."""

import random
import statistics
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum

from combat.fight.fight import Fight
from combat.fight.health import ALIVE, DEAD, death_state
from combat.lasting_effects.sides import on_party_side
from combat.simulation.setup import FightSetup, fresh_combatants
from combat.simulation.tactics import HealThenWeakest, has_damage_action
from combat.simulation.turn import (
    ASKER_POLICIES,
    SimulatedFight,
    new_fight,
    start,
    take_turn,
)

# A fight still going once this many rounds are played stops, timed out.
ROUND_LIMIT = 20


class Outcome(Enum):
    """How a simulated fight ended. A side is down when none of its
    creatures is up (each is dying, stable or dead); the party's side being
    down is the monsters' win, even when the monsters are down too."""

    PARTY_WON = "the party won"
    MONSTERS_WON = "the monsters won"
    TIMED_OUT = "timed out"


@dataclass(frozen=True)
class PlayedFight:
    """One simulated fight, played to its end: the fight with what it left
    (sim), the tactic that played it, the run's combatants (as fresh_
    combatants made them, now as the fight left them), how it ended and the
    rounds played (the round of the last turn taken; 0 when it ended before
    any turn)."""

    sim: SimulatedFight
    tactic: HealThenWeakest
    combatants: list[dict]
    outcome: Outcome
    rounds: int


@dataclass
class NotSimulated:
    """What a batch's fights left undone, each counted by name over all its
    runs: the triggers declined (by row), what wasn't used for being out of
    what it spends (by what it was, "Cast Fireball"), the damage rows the
    tactic couldn't judge (by row), and the prompts the core left for the GM
    (by kind, "OpportunityAttackPrompt"). And, found once from the setup, the
    combatants with no damaging Action the tactic can use, by name."""

    declined: Counter[str] = field(default_factory=Counter)
    refused: Counter[str] = field(default_factory=Counter)
    skipped: Counter[str] = field(default_factory=Counter)
    prompts: Counter[str] = field(default_factory=Counter)
    nothing_to_use: list[str] = field(default_factory=list)


@dataclass
class Report:
    """A batch of simulated fights, summed: each fight's outcome, the fights
    in which every player character died (wipe_outs), the fights each
    player character died in (deaths, by name, with every player character
    a key, 0 for one who never died: its keys are who the player characters
    are), the times each of the run's
    combatants dropped to 0 Hit Points (drops_to_0, by name), each fight's
    rounds, the rows used as a Bonus Action (bonus_actions_used, by row),
    the triggers the Asker used (triggers_accepted, by row), what
    wasn't simulated, and the rules that played the fights:
    the tactic's name, and the Asker's and the tactic's policies."""

    tactic: str
    policies: tuple[str, ...]
    outcomes: Counter[Outcome] = field(default_factory=Counter)
    wipe_outs: int = 0
    deaths: Counter[str] = field(default_factory=Counter)
    drops_to_0: Counter[str] = field(default_factory=Counter)
    rounds: list[int] = field(default_factory=list)
    bonus_actions_used: Counter[str] = field(default_factory=Counter)
    triggers_accepted: Counter[str] = field(default_factory=Counter)
    not_simulated: NotSimulated = field(default_factory=NotSimulated)

    @property
    def runs(self) -> int:
        return len(self.rounds)

    @property
    def party_wins(self) -> int:
        return self.outcomes[Outcome.PARTY_WON]

    @property
    def monster_wins(self) -> int:
        return self.outcomes[Outcome.MONSTERS_WON]

    @property
    def timed_out(self) -> int:
        return self.outcomes[Outcome.TIMED_OUT]

    @property
    def mean_rounds(self) -> float:
        return statistics.fmean(self.rounds)

    @property
    def rounds_spread(self) -> float:
        """The standard deviation of the fights' rounds."""
        return statistics.pstdev(self.rounds)

    def add(self, played: PlayedFight):
        """Count one more fight."""
        self.outcomes[played.outcome] += 1
        self.rounds.append(played.rounds)
        players = [c for c in played.combatants if c.get("_is_player")]
        dead = 0
        for char in players:
            died = death_state(char) == DEAD
            self.deaths[char["name"]] += int(died)
            dead += int(died)
        if players and dead == len(players):
            self.wipe_outs += 1
        for char in played.combatants:
            self.drops_to_0[char["name"]] += char["stats"]["times_downed"]
        self.bonus_actions_used.update(played.sim.bonus_actions_used)
        self.triggers_accepted.update(played.sim.asker.accepted)
        not_simulated = self.not_simulated
        not_simulated.declined.update(played.sim.asker.declined)
        not_simulated.refused.update(played.sim.asker.refused)
        not_simulated.skipped.update(played.tactic.skipped)
        for kind, count in played.sim.not_simulated.items():
            not_simulated.prompts[kind.__name__] += count


def run_batch(
    setup: FightSetup,
    *,
    runs: int,
    seed: int,
    round_limit: int = ROUND_LIMIT,
    on_run: Callable[[int], None] | None = None,
) -> Report:
    """`runs` fights of setup, random seeded with `seed` before the first,
    each stopped as timed out once `round_limit` rounds are played.
    `on_run`, if given, is called after each fight with the number of
    fights played so far, so a caller can show progress."""
    if runs < 1:
        raise ValueError(f"a batch needs at least 1 run, not {runs}")
    if round_limit < 1:
        raise ValueError(f"the round limit must be at least 1, not {round_limit}")
    random.seed(seed)
    report = Report(
        tactic=HealThenWeakest.name,
        policies=ASKER_POLICIES + HealThenWeakest.policies,
        not_simulated=NotSimulated(nothing_to_use=without_damage_actions(setup)),
    )
    for played_so_far in range(1, runs + 1):
        report.add(play_fight(fresh_combatants(setup), round_limit))
        if on_run is not None:
            on_run(played_so_far)
    return report


def play_fight(combatants: list[dict], round_limit: int) -> PlayedFight:
    """One fight of a run's `combatants` (fresh_combatants), started and
    played turn by turn with a new HealThenWeakest until a side is down, or
    until `round_limit` rounds are played (timed out)."""
    sim = new_fight(combatants)
    tactic = HealThenWeakest()
    start(sim)
    rounds = 0
    while True:
        outcome = outcome_of(sim.fight)
        if outcome is not None:
            break
        if sim.fight.round_number > round_limit:
            outcome = Outcome.TIMED_OUT
            break
        rounds = sim.fight.round_number
        take_turn(sim, tactic, bonus_action=tactic.bonus_action)
    return PlayedFight(sim, tactic, combatants, outcome, rounds)


def outcome_of(fight: Fight) -> Outcome | None:
    """Who has won the fight so far, as Outcome says; None while both sides
    have a creature up."""
    if side_is_down(fight, party_side=True):
        return Outcome.MONSTERS_WON
    if side_is_down(fight, party_side=False):
        return Outcome.PARTY_WON
    return None


def side_is_down(fight: Fight, *, party_side: bool) -> bool:
    """Whether none of the fight's creatures on the party's side (or, with
    party_side False, the other side) is up."""
    for char in fight.characters:
        if on_party_side(char) == party_side and death_state(char) == ALIVE:
            return False
    return True


def without_damage_actions(setup: FightSetup) -> list[str]:
    """The names of setup's combatants with no damaging Action the tactic
    can use (tactics.py's has_damage_action), as a run starts them."""
    combatants = fresh_combatants(setup)
    sim = new_fight(combatants)
    names: list[str] = []
    for char in combatants:
        if not has_damage_action(sim, char):
            names.append(char["name"])
    return names
