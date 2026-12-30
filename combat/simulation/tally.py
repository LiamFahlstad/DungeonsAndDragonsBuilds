"""What each combatant did in simulated fights, counted for the report: the
Stats. Most come from the statistics the fight core keeps on each combatant;
the core keeps none of the attacks made or of who helped whom back up, so
tallied counts those as rows are used."""

from collections import Counter
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import Enum, auto

from combat.fight.apply_hooks import ApplyHooks
from combat.fight.health import ALIVE, DEAD, death_state
from combat.fight.outcome_triggers import collect_outcomes
from combat.fight.step import Step
from combat.lasting_effects.outcomes import AttackOutcome


class Stat(Enum):
    """What is counted for a combatant."""

    # After Resistance, Immunity and Vulnerability, to any creature: with what
    # Temporary Hit Points soak up, and what goes past 0 Hit Points.
    DAMAGE_DEALT = auto()
    DAMAGE_TAKEN = auto()
    # Hit Points really regained, by whoever it healed, and by itself.
    HEALING_DONE = auto()
    HEALING_RECEIVED = auto()
    # All it gave, even to one who kept the more it had.
    TEMP_HP_GIVEN = auto()
    # Attack rolls, those of triggered rows too, and the ones that hit. A
    # saving throw spell makes none. One that makes a summon vanish at 0 Hit
    # Points is missed: the core reports no outcome of it.
    ATTACKS = auto()
    HITS = auto()
    # Pact Magic slots too.
    SPELL_SLOTS = auto()
    # Creatures it dropped to 0 Hit Points, and the times it dropped itself.
    KNOCKOUTS = auto()
    DROPS = auto()
    # Times a row it used brought another creature at 0 Hit Points back up.
    HELPED_UP = auto()


# The core's own name for each Stat it keeps (combat/fight/stats.py).
_KEPT_BY_THE_CORE = {
    Stat.DAMAGE_DEALT: "damage_dealt",
    Stat.DAMAGE_TAKEN: "damage_taken",
    Stat.HEALING_DONE: "healing_done",
    Stat.HEALING_RECEIVED: "healing_received",
    Stat.TEMP_HP_GIVEN: "temp_hp_granted",
    Stat.SPELL_SLOTS: "spell_slots_used",
    Stat.KNOCKOUTS: "knockouts",
    Stat.DROPS: "times_downed",
}


@dataclass
class Tally:
    """What the core doesn't count of one fight, by the name of who did it."""

    attacks: Counter[str] = field(default_factory=Counter)
    hits: Counter[str] = field(default_factory=Counter)
    helped_up: Counter[str] = field(default_factory=Counter)

    def stats_of(self, char: dict) -> Counter[Stat]:
        """Every Stat of char, a combatant of the fight tallied."""
        stats = Counter(
            {stat: char["stats"][key] for stat, key in _KEPT_BY_THE_CORE.items()}
        )
        name = char["name"]
        stats[Stat.ATTACKS] = self.attacks[name]
        stats[Stat.HITS] = self.hits[name]
        stats[Stat.HELPED_UP] = self.helped_up[name]
        return stats


@contextmanager
def tallied(
    step: Step,
    hooks: ApplyHooks,
    tally: Tally,
    user: dict,
    targets: Iterable[dict],
    *,
    ask: bool,
) -> Iterator[None]:
    """Collect the outcomes of user using a row on targets inside, as
    collect_outcomes does (`ask` is its), and count its attacks and whom it
    helped up. A row used inside another's collection has its attacks counted
    by the outer one."""
    is_outermost = step.collector.outcomes is None
    down = [char for char in targets if death_state(char) not in (ALIVE, DEAD)]
    with collect_outcomes(step, hooks, ask=ask):
        yield
        if is_outermost:
            for outcome in step.collector.outcomes or ():
                if isinstance(outcome, AttackOutcome):
                    attacker = outcome.attacker["name"]
                    tally.attacks[attacker] += 1
                    tally.hits[attacker] += int(outcome.hits)
        for char in down:
            if char is not user and death_state(char) == ALIVE:
                tally.helped_up[user["name"]] += 1
