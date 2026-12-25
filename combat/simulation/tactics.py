"""What a simulated creature does with its turn: tactics, each a Choice
(turn.py) that follows plain, named rules a reader can check. The *_POLICY
texts say them, for the report.

A tactic only chooses. It rolls no die: a row is judged by what it does on
average, from rules/odds.py's chances and the Dice of its rolls, and the core
rolls the dice once the row is used (turn.py's use_row)."""

from collections import Counter
from dataclasses import dataclass, field
from typing import ClassVar

from combat.fight.attack_rolls import armor_in_use
from combat.fight.conditions import incapacitated_by
from combat.fight.health import ALIVE, DYING, death_state
from combat.fight.picker.effect_options import effect_options
from combat.fight.resources import effect_lacks
from combat.fight.saves import AmountKind, CustomEffect, EffectOption, save_modifier
from combat.lasting_effects.sides import on_party_side
from combat.simulation.turn import RowUse, SimulatedFight
from combat.turns import ActionCost
from combat_effects.combat_effect import EffectRoll
from rules.dice import DiceRollCondition, Die
from rules.odds import attack_hit_chance, critical_hit_chance, probability_of_success

ACTIONS_ONLY_POLICY = (
    "only a row that takes an Action is used, and only one a turn: no Bonus"
    " Action, Reaction or rider"
)
HEAL_DYING_POLICY = (
    "a dying ally is healed first, the one with the most failed Death Saving"
    " Throws, with the Action that heals the most on average"
)
DAMAGE_POLICY = (
    "otherwise the enemy with the fewest Hit Points is attacked, with the"
    " Action that deals it the most damage on average: an attack's chance to"
    " hit (a 1 always misses, a 20 always hits and is a Critical Hit), or a"
    " save's chance to fail (half the damage on a success, for one that deals"
    " half); Advantage, Disadvantage, Resistance, Immunity and Vulnerability"
    " are not foreseen"
)
AREA_POLICY = "an area catches only the one creature it's aimed at"

# The faces of the d20 a saving throw is rolled with.
_D20 = Die.D20
# What a tactic expects of a d20 roll: neither Advantage nor Disadvantage.
_NEUTRAL = DiceRollCondition.NEUTRAL


@dataclass
class HealThenWeakest:
    """The first tactic: HEAL_DYING_POLICY, else DAMAGE_POLICY, by
    ACTIONS_ONLY_POLICY and AREA_POLICY. A creature that can't take actions
    (is Incapacitated) uses nothing.

    A damage row it can't judge is passed over, and counted in `skipped` by
    row name each time it is: one whose roll has no DC or attack bonus (the
    Use / Cast dialog would keep its last), or whose damage type is left to
    choose (the dialog would ask)."""

    name: ClassVar[str] = "heal the dying, then hit the weakest"
    policies: ClassVar[tuple[str, ...]] = (
        ACTIONS_ONLY_POLICY,
        HEAL_DYING_POLICY,
        DAMAGE_POLICY,
        AREA_POLICY,
    )

    skipped: Counter[str] = field(default_factory=Counter)

    def __call__(self, sim: SimulatedFight, actor: dict) -> RowUse | None:
        """What actor uses: a healing Action on the dying ally, else the
        damaging Action on the weakest enemy, else None (and None when it is
        Incapacitated)."""
        if incapacitated_by(actor) is not None:
            return None
        rows = usable_actions(sim, actor)
        use = heal_dying_ally(sim, actor, rows)
        if use is None:
            use = self.hit_weakest_enemy(sim, actor, rows)
        return use

    def hit_weakest_enemy(
        self, sim: SimulatedFight, actor: dict, rows: list[EffectOption]
    ) -> RowUse | None:
        """The row of `rows` that deals the weakest enemy the most damage on
        average, on it; the first listed of equals. None with no enemy left
        or no row that would deal it any."""
        target = weakest_enemy(sim, actor)
        if target is None:
            return None
        best: EffectOption | None = None
        best_damage = 0.0
        for row in rows:
            if row.amount_kind != AmountKind.DAMAGE:
                continue
            damage = expected_damage(row, target)
            if damage is None:
                self.skipped[row.name] += 1
                continue
            if damage > best_damage:
                best, best_damage = row, damage
        if best is None:
            return None
        return RowUse(actor, best, (target,))


def usable_actions(sim: SimulatedFight, actor: dict) -> list[EffectOption]:
    """actor's picker rows that take its Action and roll damage or healing on
    a target, that it can use now: not spent (is_unavailable), and not
    lacking anything they spend (resources.py's effect_lacks: the Action
    itself, but for a monster's row, which carries no action cost; a spell
    slot, a feature's uses, a recharge). A row that goes on
    its user is left out: it can't be aimed at an ally or an enemy."""
    usable = []
    for _, rows in effect_options(actor, all_spells=()):
        for row in rows:
            if not row.rolls or row.targets_self or row.is_unavailable:
                continue
            if not takes_an_action(actor, row) or lacks_what_it_spends(sim, actor, row):
                continue
            usable.append(row)
    return usable


def has_damage_action(sim: SimulatedFight, actor: dict) -> bool:
    """Whether actor has a damaging Action the tactic can use now: one of
    its usable_actions that deals damage."""
    for row in usable_actions(sim, actor):
        if row.amount_kind == AmountKind.DAMAGE:
            return True
    return False


def takes_an_action(char: dict, row: EffectOption) -> bool:
    """Whether using char's row takes its Action: a monster's row when it's
    one of its stat block's Actions (a monster's rows carry no action_cost),
    any other row by its action_cost."""
    if row.monster_action is not None:
        for ability in char.get("actions") or []:
            if ability.name == row.monster_action.name:
                return True
        return False
    return row.action_cost == ActionCost.ACTION


def lacks_what_it_spends(sim: SimulatedFight, user: dict, row: EffectOption) -> bool:
    """Whether user is out of something using `row` spends, as the core
    checks it before applying (effect_lacks), with what picking the row
    fills in for its costs: its slot level and its action, as picked.py's
    picked_effect fills them (which this can't call: it rolls the damage)."""
    costs = CustomEffect(
        slot_level=row.slot_level, action_cost=row.action_cost, pick=row
    )
    for lack in effect_lacks(sim.fight.phase, user, costs):
        if lack is not None:
            return True
    return False


def heal_dying_ally(
    sim: SimulatedFight, actor: dict, rows: list[EffectOption]
) -> RowUse | None:
    """The row of `rows` that heals the most on average, on the dying ally
    with the most failed Death Saving Throws (the first listed of equals).
    None with no dying ally or no healing row."""
    patient = None
    for char in sim.fight.characters:
        if char is actor or death_state(char) != DYING:
            continue
        if on_party_side(char) != on_party_side(actor):
            continue
        if patient is None or _failed_death_saves(char) > _failed_death_saves(patient):
            patient = char
    if patient is None:
        return None
    best: EffectOption | None = None
    for row in rows:
        if row.amount_kind != AmountKind.HEALING:
            continue
        if best is None or _average(row) > _average(best):
            best = row
    if best is None:
        return None
    return RowUse(actor, best, (patient,))


def weakest_enemy(sim: SimulatedFight, actor: dict) -> dict | None:
    """The creature with the fewest Hit Points that is up, still in the
    fight and on the other side from actor; the first listed of equals."""
    weakest = None
    for char in sim.fight.characters:
        if death_state(char) != ALIVE or on_party_side(char) == on_party_side(actor):
            continue
        if weakest is None or char["hp"] < weakest["hp"]:
            weakest = char
    return weakest


def expected_damage(row: EffectOption, target: dict) -> float | None:
    """The damage `row` deals target on average, with every use of it (each
    of Scorching Ray's rays): for an attack, its chance to hit times its
    damage, plus a Critical Hit's extra dice at a 20's chance; for a save,
    the target's chance to fail times its damage, plus half of it on a
    success for one that deals half; for a row that rolls neither, its
    damage. An attack on a target with no Armor Class hits, as the core
    deals its damage with no AC to check it against. None when
    it can't be told: no attack bonus or DC, or a damage type left to choose."""
    rolls = row.rolls_at(row.slot_level)
    for roll in rolls:
        if roll.damage_type is None:
            return None
    average = _average(row)
    if row.roll == EffectRoll.ATTACK:
        if row.bonus is None:
            return None
        armor_class = armor_in_use(target)
        if armor_class is None:
            hits = 1.0
        else:
            hits = attack_hit_chance(armor_class, row.bonus, _NEUTRAL)
        critical_extra = 0.0
        for roll in rolls:
            critical_extra += roll.dice.critical.average - roll.dice.average
        per_use = hits * average + critical_hit_chance(_NEUTRAL) * critical_extra
    elif row.roll == EffectRoll.SAVE:
        if row.dc is None or row.ability is None:
            return None
        saves = probability_of_success(
            row.dc, _D20, _NEUTRAL, save_modifier(target, row.ability)
        )
        per_use = (1 - saves) * average
        if row.half_on_save:
            per_use += saves * average / 2
    else:
        per_use = average
    return per_use * row.instances_at(row.slot_level)


def _average(row: EffectOption) -> float:
    """What one use of row's rolls comes to on average, at its slot level."""
    total = 0.0
    for roll in row.rolls_at(row.slot_level):
        total += roll.dice.average
    return total


def _failed_death_saves(char: dict) -> int:
    return char["death_saves_fail"]
