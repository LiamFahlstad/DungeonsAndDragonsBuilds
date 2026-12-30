"""Batches of simulated fights of one encounter (setup.py's FightSetup), each
played to its end through turn.py with a new HealThenAttack tactic that
picks its targets by the batch's TargetPolicies (targets.py), and their
Report: who won, who died or dropped to 0 Hit Points, how many rounds
the fights took, and what the simulation didn't do.

random is seeded before each fight, from the batch's seed and the fight's
number (run_seed), so the same seed plays the same fights, whether one
process plays them all (run_batch) or several share them
(run_batch_in_parallel). Nothing here rolls a die; the core does, as each
row is used."""

import random
import statistics
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from enum import Enum
from functools import partial
from typing import Self

from combat.fight.fight import Fight
from combat.fight.health import ALIVE, DEAD, death_state
from combat.lasting_effects.sides import on_party_side
from combat.simulation.setup import FightSetup, fresh_combatants
from combat.simulation.tactics import (
    HealThenAttack,
    has_damage_action,
    is_unread_multiattack,
)
from combat.simulation.tally import Stat
from combat.simulation.targets import (
    DEFAULT_TARGETS,
    TargetChooser,
    TargetPolicies,
)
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
    tactic: HealThenAttack
    combatants: list[dict]
    outcome: Outcome
    rounds: int


@dataclass
class NotSimulated:
    """What a batch's fights left undone, each counted by name over all its
    runs: the triggers declined (by row), what wasn't used for being out of
    what it spends (by what it was, "Cast Fireball"), the damage rows the
    tactic couldn't judge (by row), and the prompts the core left for the GM
    (by kind, "OpportunityAttackPrompt"). And, found once from the setup, by
    name, the combatants with no damaging Action the tactic can use, and those
    that make one attack because their Multiattack isn't in its fields."""

    declined: Counter[str] = field(default_factory=Counter)
    refused: Counter[str] = field(default_factory=Counter)
    skipped: Counter[str] = field(default_factory=Counter)
    prompts: Counter[str] = field(default_factory=Counter)
    nothing_to_use: list[str] = field(default_factory=list)
    one_attack: list[str] = field(default_factory=list)


@dataclass
class Report:
    """A batch of simulated fights, summed: each fight's outcome, the fights
    in which every player character died (wipe_outs), the fights each
    player character died in (deaths, by name, with every player character
    a key, 0 for one who never died: its keys are who the player characters
    are), the times each of the run's
    combatants dropped to 0 Hit Points (drops_to_0, by name), what each of
    them did (stats, by name: tally.py's Stat), each fight's
    rounds, the rows used as a Bonus Action (bonus_actions_used, by row),
    the triggers the Asker used (triggers_accepted, by row), what
    wasn't simulated, and the rules that played the fights:
    the tactic's name, and the Asker's, the tactic's and both sides' target
    policies."""

    tactic: str
    policies: tuple[str, ...]
    outcomes: Counter[Outcome] = field(default_factory=Counter)
    wipe_outs: int = 0
    deaths: Counter[str] = field(default_factory=Counter)
    drops_to_0: Counter[str] = field(default_factory=Counter)
    stats: dict[str, Counter[Stat]] = field(default_factory=dict)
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
            self.add_stats(char["name"], played.sim.hooks.tally.stats_of(char))
        self.bonus_actions_used.update(played.sim.bonus_actions_used)
        self.triggers_accepted.update(played.sim.asker.accepted)
        not_simulated = self.not_simulated
        not_simulated.declined.update(played.sim.asker.declined)
        not_simulated.refused.update(played.sim.asker.refused)
        not_simulated.skipped.update(played.tactic.skipped)
        for kind, count in played.sim.not_simulated.items():
            not_simulated.prompts[kind.__name__] += count

    def add_stats(self, name: str, stats: Counter[Stat]):
        """Count stats, some more fights' of the combatant called name."""
        self.stats.setdefault(name, Counter()).update(stats)

    def damage_per_round(self, name: str) -> float:
        """The damage the combatant called name dealt for each round its
        fights lasted, those it was down for among them; 0 when none was
        played."""
        rounds = sum(self.rounds)
        return self.stats[name][Stat.DAMAGE_DEALT] / rounds if rounds else 0.0

    def merge(self, other: Self):
        """Count other's fights too (a report of the same setup's fights,
        played apart: by another process, or one fight at a time)."""
        self.outcomes.update(other.outcomes)
        self.wipe_outs += other.wipe_outs
        self.deaths.update(other.deaths)
        self.drops_to_0.update(other.drops_to_0)
        for name, stats in other.stats.items():
            self.add_stats(name, stats)
        self.rounds += other.rounds
        self.bonus_actions_used.update(other.bonus_actions_used)
        self.triggers_accepted.update(other.triggers_accepted)
        not_simulated, theirs = self.not_simulated, other.not_simulated
        not_simulated.declined.update(theirs.declined)
        not_simulated.refused.update(theirs.refused)
        not_simulated.skipped.update(theirs.skipped)
        not_simulated.prompts.update(theirs.prompts)


# What makes a batch's FightSetup, for a worker process to make its own (a
# built character can't be sent to one): a module-level function, or a
# functools.partial of one, so it can be pickled.
SetupMaker = Callable[[], FightSetup]


def run_seed(seed: int, run: int) -> str:
    """What random is seeded with before fight number `run` (from 1) of a
    batch seeded with `seed`: its own, so the fight plays the same whichever
    process plays it, and whatever fights come before it."""
    return f"{seed}/{run}"


def run_batch(
    setup: FightSetup,
    *,
    runs: int,
    seed: int,
    round_limit: int = ROUND_LIMIT,
    targets: TargetPolicies = DEFAULT_TARGETS,
    on_run: Callable[[int], None] | None = None,
) -> Report:
    """`runs` fights of setup played one after another in this process,
    random seeded before each (run_seed), each stopped as timed out once
    `round_limit` rounds are played, each side picking whom it attacks by
    `targets`. `on_run`, if given, is called after
    each fight with the number of fights played so far, so a caller can
    show progress."""
    _check_batch(runs, round_limit)
    report = new_report(left_out_of(setup), targets)
    for run in range(1, runs + 1):
        report.merge(play_run(setup, seed, run, round_limit, targets))
        if on_run is not None:
            on_run(run)
    return report


def run_batch_in_parallel(
    make_setup: SetupMaker,
    *,
    workers: int,
    runs: int,
    seed: int,
    round_limit: int = ROUND_LIMIT,
    targets: TargetPolicies = DEFAULT_TARGETS,
    on_run: Callable[[int], None] | None = None,
) -> Report:
    """run_batch's report, its fights shared out among `workers` worker
    processes, each making its own setup with make_setup once. The fights
    are seeded and summed as run_batch does it, in their order, so the
    report is the same as run_batch(make_setup(), ...)'s. `on_run` is called
    in this process, as each fight's result comes back in order. A ValueError
    for fewer than 1 worker (from ProcessPoolExecutor)."""
    _check_batch(runs, round_limit)
    report = new_report(left_out_of(make_setup()), targets)
    play = partial(_play_in_worker, seed=seed, round_limit=round_limit, targets=targets)
    with ProcessPoolExecutor(
        max_workers=workers, initializer=_start_worker, initargs=(make_setup,)
    ) as pool:
        for played_so_far, one in enumerate(pool.map(play, range(1, runs + 1)), 1):
            report.merge(one)
            if on_run is not None:
                on_run(played_so_far)
    return report


def _check_batch(runs: int, round_limit: int):
    """A ValueError unless a batch has at least 1 run and 1 round."""
    if runs < 1:
        raise ValueError(f"a batch needs at least 1 run, not {runs}")
    if round_limit < 1:
        raise ValueError(f"the round limit must be at least 1, not {round_limit}")


def new_report(not_simulated: NotSimulated, targets: TargetPolicies) -> Report:
    """A report of no fights yet: the tactic, the rules that play the
    fights (`targets` among them), and what isn't simulated of a batch's setup
    (left_out_of; nothing in a report of one fight, to be merged)."""
    return Report(
        tactic=HealThenAttack.name,
        policies=ASKER_POLICIES + HealThenAttack.policies + targets.texts,
        not_simulated=not_simulated,
    )


def play_run(
    setup: FightSetup, seed: int, run: int, round_limit: int, targets: TargetPolicies
) -> Report:
    """Fight number `run` of a batch of setup seeded with `seed`, played
    with random seeded for it (run_seed), as a report of that one fight."""
    random.seed(run_seed(seed, run))
    report = new_report(NotSimulated(), targets)
    report.add(play_fight(fresh_combatants(setup), round_limit, targets))
    return report


# A worker process's own setup, made once as the process starts
# (_start_worker), for each fight it's given (_play_in_worker).
_worker_setup: FightSetup | None = None


def _start_worker(make_setup: SetupMaker):
    global _worker_setup
    _worker_setup = make_setup()


def _play_in_worker(
    run: int, *, seed: int, round_limit: int, targets: TargetPolicies
) -> Report:
    if _worker_setup is None:
        raise RuntimeError("a worker plays a fight before its setup is made")
    return play_run(_worker_setup, seed, run, round_limit, targets)


def play_fight(
    combatants: list[dict], round_limit: int, targets: TargetPolicies
) -> PlayedFight:
    """One fight of a run's `combatants` (fresh_combatants), started and
    played turn by turn with a new HealThenAttack, its targets picked by
    `targets` with nobody held yet, until a side is down, or until
    `round_limit` rounds are played (timed out).
    """
    sim = new_fight(combatants)
    tactic = HealThenAttack(TargetChooser(targets))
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
        take_turn(
            sim,
            tactic,
            next_attack=tactic.next_attack,
            bonus_action=tactic.bonus_action,
            bonus_action_after=tactic.bonus_action_after,
        )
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


def left_out_of(setup: FightSetup) -> NotSimulated:
    """What the tactic can't use of setup's combatants, as a run starts them:
    the names of those with no damaging Action (tactics.py's
    has_damage_action), and with a Multiattack that isn't in its fields
    (is_unread_multiattack)."""
    combatants = fresh_combatants(setup)
    sim = new_fight(combatants)
    left_out = NotSimulated()
    for char in combatants:
        if not has_damage_action(sim, char):
            left_out.nothing_to_use.append(char["name"])
        if is_unread_multiattack(char):
            left_out.one_attack.append(char["name"])
    return left_out
