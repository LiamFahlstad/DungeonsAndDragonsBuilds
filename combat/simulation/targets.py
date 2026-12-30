"""Which enemy a simulated creature attacks: the target policies, one for
each side of a fight (TargetPolicies), and the TargetChooser that follows them
through one fight. TARGET_POLICY_TEXTS says each, for the report.

A random pick isn't a die roll. It uses the random module, which is seeded
before each fight (runner.py), so the same seed still plays the same fight."""

import random
from dataclasses import dataclass, field
from enum import StrEnum

from combat.lasting_effects.sides import on_party_side
from combat.simulation.tactics import (
    actions_left,
    enemies_up,
    expected_damage,
    nearest_death,
)
from combat.simulation.turn import SimulatedFight


class TargetPolicy(StrEnum):
    """How a creature picks the enemy it attacks, by the name the command
    line takes. TARGET_POLICY_TEXTS says what each does."""

    WEAKEST = "weakest"
    RANDOM = "random"
    THREAT = "threat"
    HOLD = "hold"


TARGET_POLICY_TEXTS = {
    TargetPolicy.WEAKEST: (
        "the enemy that is up with the fewest Hit Points, the first listed of equals"
    ),
    TargetPolicy.RANDOM: "an enemy that is up, picked at random for each attack",
    TargetPolicy.THREAT: (
        "the enemy that is up whose best Action, of those it has left (its spell"
        " slot, use or recharge not spent), would deal the attacker the most damage"
        " on average, one that can't be judged counting as none; of equals, the one"
        " with the fewest Hit Points, then the first listed"
    ),
    TargetPolicy.HOLD: (
        "the enemy this attacker picked last, until it drops to 0 Hit Points (even"
        " if it is healed back up since) or is no longer an enemy in the fight;"
        " then an enemy that is up, picked at random"
    ),
}


FINISH_DYING_POLICY = (
    "a monster attacks a dying enemy before any that is up: the one with the most"
    " failed Death Saving Throws, the first listed of equals; a Stable one is left"
    " alone"
)
SPARE_DYING_POLICY = "a dying enemy is left alone: only one that is up is attacked"


@dataclass(frozen=True)
class TargetPolicies:
    """The target policy of each side of a fight, and whether the monsters
    finish off the dying first (FINISH_DYING_POLICY). By default
    both attack the weakest, and the monsters finish the dying: the monsters'
    defaults are meant to be hard on the party."""

    monsters: TargetPolicy = TargetPolicy.WEAKEST
    party: TargetPolicy = TargetPolicy.WEAKEST
    finish_dying: bool = True

    @property
    def texts(self) -> tuple[str, ...]:
        """What the report says of the policies."""
        return (
            FINISH_DYING_POLICY if self.finish_dying else SPARE_DYING_POLICY,
            f"the monsters' targets ({self.monsters}):"
            f" {TARGET_POLICY_TEXTS[self.monsters]}",
            f"the party's targets ({self.party}): {TARGET_POLICY_TEXTS[self.party]}",
        )


DEFAULT_TARGETS = TargetPolicies()


@dataclass(frozen=True)
class HeldTarget:
    """An enemy an attacker holds on to, and how often it had dropped to 0
    Hit Points when it was picked: once it has dropped again it's let go,
    even if it was healed back up."""

    enemy: dict
    times_downed: int


@dataclass
class TargetChooser:
    """Picks targets by `policies` in one fight: a tactic's ChooseTarget
    (tactics.py). Each fight needs a new one, since it remembers whom each
    attacker holds on to (held, by the attacker's name)."""

    policies: TargetPolicies = DEFAULT_TARGETS
    held: dict[str, HeldTarget] = field(default_factory=dict)

    def __call__(self, sim: SimulatedFight, attacker: dict) -> dict | None:
        """The enemy attacker attacks: for a monster, with finish_dying, the
        dying one nearest death, else one that is up, by its side's policy.
        None when there is none."""
        if self.policies.finish_dying and not on_party_side(attacker):
            dying = nearest_death(
                [char for char in sim.fight.characters if on_party_side(char)]
            )
            if dying is not None:
                return dying
        enemies = enemies_up(sim, attacker)
        if not enemies:
            return None
        if on_party_side(attacker):
            policy = self.policies.party
        else:
            policy = self.policies.monsters
        match policy:
            case TargetPolicy.WEAKEST:
                return weakest(enemies)
            case TargetPolicy.RANDOM:
                return random.choice(enemies)
            case TargetPolicy.THREAT:
                return biggest_threat(sim, attacker, enemies)
            case TargetPolicy.HOLD:
                return self.hold(attacker, enemies)

    def hold(self, attacker: dict, enemies: list[dict]) -> dict:
        """The one of `enemies` attacker holds on to; a new one, picked at
        random and held from now on, when it holds none, or its last has
        dropped to 0 Hit Points or isn't one of them any more."""
        held = self.held.get(attacker["name"])
        if held is not None and _times_downed(held.enemy) == held.times_downed:
            for enemy in enemies:
                if enemy is held.enemy:
                    return enemy
        picked = random.choice(enemies)
        self.held[attacker["name"]] = HeldTarget(picked, _times_downed(picked))
        return picked


def weakest(enemies: list[dict]) -> dict:
    """The one of `enemies` with the fewest Hit Points; the first listed of
    equals."""
    return min(enemies, key=lambda enemy: enemy["hp"])


def biggest_threat(sim: SimulatedFight, attacker: dict, enemies: list[dict]) -> dict:
    """The one of `enemies` that threatens attacker the most (threat_to); the
    weakest of equals."""
    threats = [threat_to(sim, attacker, enemy) for enemy in enemies]
    most = max(threats)
    return weakest([enemy for enemy, threat in zip(enemies, threats) if threat == most])


def threat_to(sim: SimulatedFight, attacker: dict, enemy: dict) -> float:
    """The damage enemy's best Action, of those it has left (actions_left:
    this turn's may be used already), would deal attacker on average
    (expected_damage); 0 when it has none that can be judged (a healing one
    can't be)."""
    most = 0.0
    for row in actions_left(sim, enemy):
        damage = expected_damage(row, attacker)
        if damage is not None:
            most = max(most, damage)
    return most


def _times_downed(char: dict) -> int:
    return char["stats"]["times_downed"]
