"""What a simulated creature does with its turn: tactics, each a Choice
(turn.py) that follows plain, named rules a reader can check. The *_POLICY
texts say them, for the report.

A tactic only chooses. It rolls no die: a row is judged by what it does on
average, from rules/odds.py's chances and the Dice of its rolls, and the core
rolls the dice once the row is used (turn.py's use_row)."""

from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from typing import ClassVar

import attr

from combat.fight.attack_rolls import armor_in_use
from combat.fight.cascade import concentration_on
from combat.fight.conditions import incapacitated_by
from combat.fight.effects_given import is_later_step_row
from combat.fight.health import ALIVE, DYING, death_state
from combat.fight.picker.effect_options import effect_options
from combat.fight.resources import effect_lacks
from combat.fight.saves import (
    AmountKind,
    CustomEffect,
    EffectOption,
    OptionKind,
    condition_names,
    save_modifier,
)
from combat.lasting_effects.active_effects import has_conditions
from combat.lasting_effects.sides import on_party_side
from combat.simulation.turn import (
    MELEE_FROM_FT,
    attacks_from_ft,
    RowUse,
    SimulatedFight,
    can_spend_on,
    needs_concentration_held,
)
from combat.turns import ActionCost
from combat_effects.combat_effect import EffectRoll
from combat_effects.modifiers import Resistance
from engine.creatures.monster_abilities import AttackSet
from engine.creatures.monster_ability_text import name_alone
from rules.abilities import Ability
from rules.damage import DamageType
from rules.dice import DiceRollCondition, Die
from rules.odds import attack_hit_chance, critical_hit_chance, probability_of_success

HEAL_DYING_BONUS_POLICY = (
    "first, before the Action, a player character's Bonus Action that heals goes"
    " on the dying ally with the most failed Death Saving Throws: the one that"
    " heals the most on average (Healing Word, a Potion of Healing), down to its"
    " last use, spell slot or potion; never a monster's or one filled in from its"
    " rules text, since whom it may heal can be said only in text (Healing"
    " Touch: Celestials only)"
)
SELF_HEALING_POLICY = (
    "with no Bonus Action spent on a dying ally, a player character at or below"
    " half its Hit Point maximum heals itself with the Bonus Action that heals the"
    " most on average (Second Wind, a Potion of Healing), while it spends"
    " nothing or has at least half of its counted uses or potions left; never"
    " with a spell, whose slot is kept for the dying and the Action, nor with a"
    " monster's row or one filled in from its rules text"
)
BONUS_ACTION_POLICY = (
    "with no Bonus Action spent on healing, still before the Action, the first"
    " row that takes one, goes on its user and gives it a condition that outlasts"
    " the turn (Rage, Divine Favor, Armor of Agathys), while it has none of those"
    " already, needs no concentration while it is concentrating, and spends"
    " nothing or has at least half of its counted uses or spell slots left; never"
    " one that only heals or harms (healing has its own rules; Flurry of Blows"
    " comes after the Action), lasts the turn alone (Dash, Dodge) or goes on"
    " another creature (Hunter's Mark, Bless)"
)
RESISTANCE_POLICY = (
    "of those lasting rows, one that gives nothing but Resistance to named damage"
    " types (Potion of Resistance) is passed over, unless it is the one whose types"
    " the enemies that are up deal the most of (the first listed of equals): the"
    " average damage on a hit or a failed save, summed over every damaging Action"
    " they have left (its spell slot, use or recharge not spent), each counted"
    " once, however many times Multiattack makes it"
)
ONE_ACTION_POLICY = (
    "then one row that takes an Action is used a turn, or a Multiattack's attacks:"
    " no Reaction or rider"
)
HEAL_DYING_POLICY = (
    "an ally still dying is healed first, the one with the most failed Death"
    " Saving Throws, with the Action that heals the most on average"
)
DAMAGE_POLICY = (
    "otherwise the enemy its side's target policy picks is attacked, with the"
    " Action that deals it the most damage on average: an attack's chance to"
    " hit (a 1 always misses, a 20 always hits and is a Critical Hit), or a"
    " save's chance to fail (half the damage on a success, for one that deals"
    " half); Advantage, Disadvantage, Resistance, Immunity and Vulnerability"
    " are not foreseen"
)
DAMAGING_BONUS_ACTION_POLICY = (
    "last, if the turn's Bonus Action isn't spent, a player character's Bonus"
    " Action that deals the enemy its side's target policy now picks the most"
    " damage on average (Flurry of Blows, Bonus Unarmed Strike, Spiritual"
    " Weapon), while its user has the conditions it needs, still concentrates"
    " on the spell it's a later step of (Spiritual Weapon's next attack), and"
    " isn't concentrating if it needs concentration, and while it spends"
    " nothing or has at least half of its counted uses or spell slots left;"
    " never a monster's or one filled in from its rules text, since what else"
    " they wait for is said only in text (Rampage, Trample, Raging Elements)"
)
MULTIATTACK_POLICY = (
    "a monster uses Multiattack, unless one other Action is worth more against its"
    " first target than all of Multiattack's attacks together, each the one worth"
    " the most of those it can be; each attack picks its target anew by its side's"
    " target policy, then is the one, of those left to make, worth the most against"
    " it, so a creature dropped by one can be finished by the next; how many it"
    " makes is set by the Hit Points it has as it starts, and it makes them all,"
    " never using what may replace one; a monster whose Multiattack isn't in its"
    " fields makes one attack"
)
FINISHING_POLICY = (
    "a dying enemy that is attacked is attacked with the Action that makes it fail"
    " the most Death Saving Throws on average: a hit is one failure, two for a"
    " Critical Hit, which any hit from within 5 feet is; a melee attack is made"
    " from within 5 feet, with Advantage (one that can be made either way, or whose"
    " range can't be told, too), and a ranged one from farther away, without; it"
    " fails a Strength or Dexterity save, and one that deals half on a success makes"
    " it fail either way; dying outright from the damage isn't foreseen"
)
CHOSEN_TYPE_POLICY = (
    "an attack whose user chooses its damage type deals the first type listed"
)
AREA_POLICY = "an area catches only the one creature it's aimed at"

# The faces of the d20 a saving throw is rolled with.
_D20 = Die.D20
# What a tactic expects of a d20 roll: neither Advantage nor Disadvantage.
_NEUTRAL = DiceRollCondition.NEUTRAL


# Which enemy the creature given attacks, picked anew for each attack: one
# that is up or dying, or None when there is none. targets.py's TargetChooser is one.
ChooseTarget = Callable[[SimulatedFight, dict], dict | None]


@dataclass(frozen=True)
class JudgedRow:
    """A row and what it's worth against a target: the damage it deals on
    average (expected_damage), or for a dying target the Death Saving Throws
    it makes it fail (expected_failures)."""

    row: EffectOption
    worth: float


@dataclass
class HealThenAttack:
    """The first tactic: a Bonus Action by HEAL_DYING_BONUS_POLICY, else
    SELF_HEALING_POLICY, else BONUS_ACTION_POLICY with RESISTANCE_POLICY
    (bonus_action), then
    HEAL_DYING_POLICY, else DAMAGE_POLICY (FINISHING_POLICY on a dying
    enemy), by ONE_ACTION_POLICY and
    AREA_POLICY (called as the turn's Choice), then a Bonus Action by
    DAMAGING_BONUS_ACTION_POLICY (bonus_action_after). With MULTIATTACK_POLICY,
    the turn's Choice gives the first attack and next_attack each further one,
    from those left to make (attacks_left). An attack's damage
    type is chosen by CHOSEN_TYPE_POLICY. A creature that can't
    take actions (is Incapacitated) uses nothing. choose_target picks the
    enemy of each attack.

    A damage row it can't judge is passed over, and counted in `skipped` by
    row name each time it is: one whose roll has no DC or attack bonus (the
    Use / Cast dialog would keep its last), or a save's whose damage type
    is left to choose (the dialog would ask)."""

    name: ClassVar[str] = "heal the dying, then attack"
    policies: ClassVar[tuple[str, ...]] = (
        HEAL_DYING_BONUS_POLICY,
        SELF_HEALING_POLICY,
        BONUS_ACTION_POLICY,
        RESISTANCE_POLICY,
        ONE_ACTION_POLICY,
        HEAL_DYING_POLICY,
        DAMAGE_POLICY,
        MULTIATTACK_POLICY,
        FINISHING_POLICY,
        CHOSEN_TYPE_POLICY,
        AREA_POLICY,
        DAMAGING_BONUS_ACTION_POLICY,
    )

    choose_target: ChooseTarget
    skipped: Counter[str] = field(default_factory=Counter)
    attacks_left: tuple[AttackSet, ...] = ()

    def __call__(self, sim: SimulatedFight, actor: dict) -> RowUse | None:
        """What actor uses: a healing Action on the dying ally, else the
        damaging Action, or the first attack of its Multiattack, on an enemy,
        else None (and None when it is Incapacitated)."""
        self.attacks_left = ()
        if incapacitated_by(actor) is not None:
            return None
        rows = usable_actions(sim, actor)
        use = heal_dying_ally(sim, actor, rows)
        if use is None:
            use = self.action_on_enemy(sim, actor, rows)
        return use

    def action_on_enemy(
        self, sim: SimulatedFight, actor: dict, rows: list[EffectOption]
    ) -> RowUse | None:
        """The damaging Action of `rows` worth the most on the enemy
        choose_target picks, or the first attack of actor's Multiattack, with
        the rest of them left to make (attacks_left), by MULTIATTACK_POLICY."""
        target = self.target_of(sim, actor, rows)
        if target is None:
            return None
        judged = self.judge(actor, rows, target)
        best = most_worth(judged)
        if best is None:
            return None
        attacks = multiattack_of(actor)
        first = most_worth(made_by(attacks, judged))
        if first is not None and best.worth <= worth_together(attacks, judged):
            best = first
            self.attacks_left = without_one(attacks, first.row)
        return RowUse(actor, best.row, (target,))

    def next_attack(self, sim: SimulatedFight, actor: dict) -> RowUse | None:
        """The next attack of the Multiattack actor is making, on the enemy
        choose_target now picks; None once it has made them all, or has no
        enemy or attack left, or is Incapacitated."""
        if not self.attacks_left or incapacitated_by(actor) is not None:
            return None
        rows = [
            row
            for row in usable_actions(sim, actor)
            if set_of(self.attacks_left, row) is not None
        ]
        use = self.attack_enemy(sim, actor, rows)
        if use is not None:
            self.attacks_left = without_one(self.attacks_left, use.option)
        return use

    def bonus_action(self, sim: SimulatedFight, actor: dict) -> RowUse | None:
        """What actor uses as its Bonus Action, before the rest of its turn:
        one that heals the dying ally, else one that heals itself while it is
        badly hurt (heal_itself), else one that lasts (lasting_row), on
        itself; None when it has none, or is Incapacitated."""
        if incapacitated_by(actor) is not None:
            return None
        rows = [
            row
            for _, options in effect_options(actor, all_spells=())
            for row in options
        ]
        healing = [
            row
            for row in rows
            if is_healing_bonus_action(actor, row)
            and not lacks_what_it_spends(sim, actor, row)
        ]
        use = heal_dying_ally(sim, actor, healing)
        if use is None:
            use = heal_itself(actor, healing)
        if use is not None:
            return use
        lasting = lasting_row(sim, actor, rows)
        if lasting is None:
            return None
        return RowUse(actor, lasting, (actor,))

    def bonus_action_after(self, sim: SimulatedFight, actor: dict) -> RowUse | None:
        """What actor uses as its Bonus Action once its Action is done: of its
        rows that is_damaging_bonus_action and that it can still pay for (the
        Bonus Action among it), the best on an enemy; None when it
        has none, or is Incapacitated."""
        if incapacitated_by(actor) is not None:
            return None
        usable = []
        for _, rows in effect_options(actor, all_spells=()):
            for row in rows:
                if not is_damaging_bonus_action(actor, row):
                    continue
                if not lacks_what_it_spends(sim, actor, row):
                    usable.append(with_type_chosen(row))
        return self.attack_enemy(sim, actor, usable)

    def attack_enemy(
        self, sim: SimulatedFight, actor: dict, rows: list[EffectOption]
    ) -> RowUse | None:
        """The row of `rows` that deals the enemy choose_target picks the most
        damage on average (expected_damage), or for a dying one makes it fail
        the most Death Saving Throws (expected_failures), on it; the first
        listed of equals. None with no
        enemy left or no row that would deal it any; no enemy is picked when
        no row deals damage."""
        target = self.target_of(sim, actor, rows)
        if target is None:
            return None
        best = most_worth(self.judge(actor, rows, target))
        if best is None:
            return None
        return RowUse(actor, best.row, (target,))

    def target_of(
        self, sim: SimulatedFight, actor: dict, rows: list[EffectOption]
    ) -> dict | None:
        """The enemy choose_target picks for one of `rows`; None, with none
        picked, when no row deals damage."""
        for row in rows:
            if row.amount_kind == AmountKind.DAMAGE:
                return self.choose_target(sim, actor)
        return None

    def judge(
        self, actor: dict, rows: list[EffectOption], target: dict
    ) -> list[JudgedRow]:
        """What each damage row of `rows` is worth against target; one that
        can't be judged is left out, and counted in skipped."""
        is_dying = death_state(target) == DYING
        judged: list[JudgedRow] = []
        for row in rows:
            if row.amount_kind != AmountKind.DAMAGE:
                continue
            if is_dying:
                worth = expected_failures(row, actor, target)
            else:
                worth = expected_damage(row, target)
            if worth is None:
                self.skipped[row.name] += 1
            else:
                judged.append(JudgedRow(row, worth))
        return judged


def most_worth(judged: list[JudgedRow]) -> JudgedRow | None:
    """The one of `judged` worth the most, the first listed of equals; None
    when none is worth anything."""
    best: JudgedRow | None = None
    for one in judged:
        if one.worth > (0.0 if best is None else best.worth):
            best = one
    return best


def multiattack_of(actor: dict) -> tuple[AttackSet, ...]:
    """The attacks actor's Multiattack makes with the Hit Points it has now;
    () when it has no Multiattack, or one whose attacks aren't in its fields."""
    for ability in actor.get("actions") or []:
        if ability.attacks:
            return tuple(
                AttackSet(attack_set.count_at(actor["hp"]), attack_set.names)
                for attack_set in ability.attacks
            )
    return ()


def is_unread_multiattack(actor: dict) -> bool:
    """Whether actor has a Multiattack whose attacks aren't in its fields, so
    that it makes one attack (MULTIATTACK_POLICY)."""
    for ability in actor.get("actions") or []:
        if name_alone(ability.name) == "Multiattack" and not ability.attacks:
            return True
    return False


def set_of(attacks: tuple[AttackSet, ...], row: EffectOption) -> AttackSet | None:
    """The first of `attacks` that `row`, a monster's, can be one of."""
    if row.monster_action is None:
        return None
    name = name_alone(row.monster_action.name)
    for attack_set in attacks:
        if name in attack_set.names:
            return attack_set
    return None


def made_by(attacks: tuple[AttackSet, ...], judged: list[JudgedRow]) -> list[JudgedRow]:
    """Those of `judged` that are one of `attacks`."""
    return [one for one in judged if set_of(attacks, one.row) is not None]


def worth_together(attacks: tuple[AttackSet, ...], judged: list[JudgedRow]) -> float:
    """What all of `attacks` are worth together, each the one worth the most
    of those it can be."""
    total = 0.0
    for attack_set in attacks:
        best = most_worth(made_by((attack_set,), judged))
        if best is not None:
            total += attack_set.count * best.worth
    return total


def without_one(
    attacks: tuple[AttackSet, ...], row: EffectOption
) -> tuple[AttackSet, ...]:
    """The attacks left of `attacks` once `row` is made."""
    made = set_of(attacks, row)
    left: list[AttackSet] = []
    for attack_set in attacks:
        if attack_set is not made:
            left.append(attack_set)
        elif attack_set.count > 1:
            left.append(replace(attack_set, count=attack_set.count - 1))
    return tuple(left)


def best_action_damage(sim: SimulatedFight, actor: dict, target: dict) -> float:
    """The damage actor's best Action, of those it has left (actions_left:
    this turn's may be used already), would deal target on average, all of a
    Multiattack's attacks counting as one Action; 0 when it has none that can
    be judged (a healing one can't be)."""
    judged: list[JudgedRow] = []
    for row in actions_left(sim, actor):
        damage = expected_damage(row, target)
        if damage is not None:
            judged.append(JudgedRow(row, damage))
    together = worth_together(multiattack_of(actor), judged)
    return max([together, *(one.worth for one in judged)])


def usable_actions(sim: SimulatedFight, actor: dict) -> list[EffectOption]:
    """actor's picker rows that take its Action and roll damage or healing on
    a target, that it can use now: not spent (is_unavailable), and not
    lacking anything they spend (resources.py's effect_lacks: the Action
    itself, but for a monster's row, which carries no action cost; a spell
    slot, a feature's uses, a carried consumable, a recharge). A row that
    goes on its user is left out: it can't be aimed at an ally or an enemy."""
    usable = []
    for _, rows in effect_options(actor, all_spells=()):
        for row in rows:
            if not row.rolls or row.targets_self or row.is_unavailable:
                continue
            if not takes_an_action(actor, row) or lacks_what_it_spends(sim, actor, row):
                continue
            usable.append(with_type_chosen(row))
    return usable


def with_type_chosen(row: EffectOption) -> EffectOption:
    """`row` with the damage type its user chooses chosen, for an attack: the
    first of its type_choices (CHOSEN_TYPE_POLICY). Any other row as it is."""
    if row.roll != EffectRoll.ATTACK or not row.type_choices:
        return row
    chosen = row.type_choices[0]
    rolls = tuple(
        attr.evolve(roll, damage_type=chosen) if roll.damage_type is None else roll
        for roll in row.rolls
    )
    return replace(row, rolls=rolls)


def actions_left(sim: SimulatedFight, actor: dict) -> list[EffectOption]:
    """actor's usable_actions as its next turn starts, with no action used
    yet: what to judge it by on another creature's turn. A spell slot, use,
    consumable or recharge it has spent still rules a row out."""
    return usable_actions(sim, {**actor, "action_uses": {}})


def has_damage_action(sim: SimulatedFight, actor: dict) -> bool:
    """Whether actor has a damaging Action the tactic can use now: one of
    its usable_actions that deals damage."""
    for row in usable_actions(sim, actor):
        if row.amount_kind == AmountKind.DAMAGE:
            return True
    return False


def is_lasting_bonus_action(actor: dict, row: EffectOption) -> bool:
    """Whether actor's row is one BONUS_ACTION_POLICY uses: it takes a Bonus
    Action, goes on actor itself, gives it at least one condition, for a
    duration (not until a turn), none of which it has already; it doesn't
    need concentration while actor is concentrating, and the spending rule
    allows it (turn.py's can_spend_on)."""
    if not takes_a_bonus_action(actor, row) or not row.targets_self:
        return False
    given = condition_names(row.condition)
    if not given or row.duration_seconds is None or row.until is not None:
        return False
    for condition in given:
        if condition in actor["conditions"]:
            return False
    if needs_concentration_held(row, actor):
        return False
    return can_spend_on(actor, row)


def lasting_row(
    sim: SimulatedFight, actor: dict, rows: list[EffectOption]
) -> EffectOption | None:
    """The first of actor's `rows` that is_lasting_bonus_action, passing over
    those that only give Resistance to named damage types but the most useful
    one (RESISTANCE_POLICY); None with no such row."""
    lasting = [row for row in rows if is_lasting_bonus_action(actor, row)]
    useful = most_useful_resistance(sim, actor, lasting)
    for row in lasting:
        if row is useful or not only_resisted_types(row):
            return row
    return None


def most_useful_resistance(
    sim: SimulatedFight, actor: dict, rows: list[EffectOption]
) -> EffectOption | None:
    """The one of `rows` that gives nothing but Resistance to named damage
    types whose types actor's enemies deal the most of (damage_by_type); the
    first listed of equals. None when they deal none of any row's types."""
    resisting = [row for row in rows if only_resisted_types(row)]
    if not resisting:
        return None
    dealt = damage_by_type(sim, enemies_up(sim, actor))
    best: EffectOption | None = None
    best_damage = 0.0
    for row in resisting:
        damage = sum(dealt[kind.value] for kind in only_resisted_types(row))
        if damage > best_damage:
            best, best_damage = row, damage
    return best


def only_resisted_types(row: EffectOption) -> set[DamageType]:
    """The damage types `row`'s conditions give Resistance to, when that is
    all they do; none for a row that does anything else (Rage) or gives
    Resistance to all damage."""
    types: set[DamageType] = set()
    for _, modifiers in row.badge_modifiers:
        for modifier in modifiers:
            if not isinstance(modifier, Resistance) or not modifier.damage_types:
                return set()
            types.update(modifier.damage_types)
    return types


def damage_by_type(
    sim: SimulatedFight, attackers: list[dict]
) -> defaultdict[str, float]:
    """The average damage of each type that the damaging Actions attackers
    have left (actions_left) deal on a hit or a failed save, added up, by the
    type's name; a roll with no type (healing, a damage type left to choose)
    isn't counted."""
    dealt: defaultdict[str, float] = defaultdict(float)
    for attacker in attackers:
        for row in actions_left(sim, attacker):
            uses = row.instances_at(row.slot_level)
            for roll in row.rolls_at(row.slot_level):
                if roll.damage_type is not None:
                    dealt[roll.damage_type] += roll.dice.average * uses
    return dealt


def is_damaging_bonus_action(actor: dict, row: EffectOption) -> bool:
    """Whether actor's row is one DAMAGING_BONUS_ACTION_POLICY uses: a Bonus
    Action its fields tell all about (is_ready_bonus_action) that deals
    damage to another creature, and that the spending rule allows (turn.py's
    can_spend_on)."""
    if not is_ready_bonus_action(actor, row):
        return False
    if not row.rolls or row.amount_kind != AmountKind.DAMAGE or row.targets_self:
        return False
    return can_spend_on(actor, row)


def is_healing_bonus_action(actor: dict, row: EffectOption) -> bool:
    """Whether actor's row is one HEAL_DYING_BONUS_POLICY and
    SELF_HEALING_POLICY choose from: a Bonus Action its fields tell all about
    (is_ready_bonus_action) that restores Hit Points, not Temporary ones."""
    if not is_ready_bonus_action(actor, row):
        return False
    return bool(row.rolls) and row.amount_kind == AmountKind.HEALING


def is_ready_bonus_action(actor: dict, row: EffectOption) -> bool:
    """Whether actor's row is a Bonus Action whose fields say all it waits
    for, and actor has that: a player character's row described by its
    fields (not a monster's, nor one read from its text), taking a Bonus
    Action by itself (no trigger offers it); actor has the conditions it
    needs, concentrates on the spell it's a later step of, and isn't
    concentrating when it needs concentration. What it spends isn't
    checked."""
    if row.monster_action is not None or not row.is_described:
        return False
    if not takes_a_bonus_action(actor, row) or row.trigger is not None:
        return False
    if not has_conditions(actor, row.needs_conditions):
        return False
    if is_later_step_row(row) and concentration_on(actor, row.spell_name) is None:
        return False
    return not needs_concentration_held(row, actor)


def takes_an_action(char: dict, row: EffectOption) -> bool:
    """Whether using char's row takes its Action (takes_action_of)."""
    return takes_action_of(char, row, ActionCost.ACTION)


def takes_a_bonus_action(char: dict, row: EffectOption) -> bool:
    """Whether using char's row takes its Bonus Action (takes_action_of)."""
    return takes_action_of(char, row, ActionCost.BONUS_ACTION)


# Where a monster's stat block lists the abilities that take each action.
_STAT_BLOCK_LISTS = {
    ActionCost.ACTION: "actions",
    ActionCost.BONUS_ACTION: "bonus_actions",
}


def takes_action_of(char: dict, row: EffectOption, cost: ActionCost) -> bool:
    """Whether using char's row takes `cost` (an Action or a Bonus Action):
    a monster's row when its stat block lists it with those (a monster's rows
    carry no action_cost), any other row by its action_cost."""
    if row.monster_action is not None:
        for ability in char.get(_STAT_BLOCK_LISTS[cost]) or []:
            if ability.name == row.monster_action.name:
                return True
        return False
    return row.action_cost == cost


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
    A row that goes on its user can't heal another. None with no dying ally
    or no healing row."""
    allies = [
        char
        for char in sim.fight.characters
        if char is not actor and on_party_side(char) == on_party_side(actor)
    ]
    patient = nearest_death(allies)
    if patient is None:
        return None
    best = _best_healing([row for row in rows if not row.targets_self])
    if best is None:
        return None
    return RowUse(actor, best, (patient,))


def nearest_death(chars: list[dict]) -> dict | None:
    """The one of `chars` that is dying with the most failed Death Saving
    Throws; the first listed of equals. None when none is dying."""
    dying = [char for char in chars if death_state(char) == DYING]
    return max(dying, key=_failed_death_saves, default=None)


def heal_itself(actor: dict, rows: list[EffectOption]) -> RowUse | None:
    """The row of `rows` that heals the most on average, on actor itself, by
    SELF_HEALING_POLICY: one that goes on its user or can be aimed at it (a
    potion), but no spell, and only what the spending rule allows (turn.py's
    can_spend_on). None above half its Hit Point maximum, or with no such
    row."""
    if actor["hp"] * 2 > actor["max_hp"]:
        return None
    best = _best_healing(
        [
            row
            for row in rows
            if row.kind != OptionKind.SPELL and can_spend_on(actor, row)
        ]
    )
    if best is None:
        return None
    return RowUse(actor, best, (actor,))


def _best_healing(rows: list[EffectOption]) -> EffectOption | None:
    """The healing row of `rows` that heals the most on average; the first
    listed of equals. None with no healing row."""
    best: EffectOption | None = None
    for row in rows:
        if row.amount_kind != AmountKind.HEALING:
            continue
        if best is None or _average(row) > _average(best):
            best = row
    return best


def enemies_up(sim: SimulatedFight, actor: dict) -> list[dict]:
    """The creatures that are up, still in the fight and on the other side
    from actor, in the fight's order."""
    enemies: list[dict] = []
    for char in sim.fight.characters:
        if death_state(char) == ALIVE and on_party_side(char) != on_party_side(actor):
            enemies.append(char)
    return enemies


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


def expected_failures(row: EffectOption, user: dict, target: dict) -> float | None:
    """The Death Saving Throws user's `row` makes target, which is dying, fail on
    average, with every use of it: one for each time it deals damage, two for
    a Critical Hit. An attack from within 5 feet (turn.py's attacks_from_ft)
    has Advantage and is a Critical Hit whenever it hits, as target is
    Unconscious; from farther away Prone's Disadvantage cancels that. target
    fails a Strength or Dexterity save. None when it can't be told, as for
    expected_damage."""
    for roll in row.rolls_at(row.slot_level):
        if roll.damage_type is None:
            return None
    if row.roll == EffectRoll.ATTACK:
        if row.bonus is None:
            return None
        near = attacks_from_ft(row, user) == MELEE_FROM_FT
        condition = DiceRollCondition.ADVANTAGE if near else _NEUTRAL
        armor_class = armor_in_use(target)
        if armor_class is None:
            hits = 1.0
        else:
            hits = attack_hit_chance(armor_class, row.bonus, condition)
        critical_hits = hits if near else critical_hit_chance(condition)
        per_use = hits + critical_hits
    elif row.roll == EffectRoll.SAVE:
        if row.dc is None or row.ability is None:
            return None
        if row.half_on_save or row.ability in (Ability.STRENGTH, Ability.DEXTERITY):
            per_use = 1.0
        else:
            per_use = 1 - probability_of_success(
                row.dc, _D20, _NEUTRAL, save_modifier(target, row.ability)
            )
    else:
        per_use = 1.0
    return per_use * row.instances_at(row.slot_level)


def _average(row: EffectOption) -> float:
    """What one use of row's rolls comes to on average, at its slot level."""
    total = 0.0
    for roll in row.rolls_at(row.slot_level):
        total += roll.dice.average
    return total


def _failed_death_saves(char: dict) -> int:
    return char["death_saves_fail"]
