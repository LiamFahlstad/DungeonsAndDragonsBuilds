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
from combat.fight.cascade import is_concentrating
from combat.fight.damage import DamageSettings
from combat.fight.death_saves import roll_death_save
from combat.fight.fight import Fight, InitiativeTie, RolledTurn, roll_initiative
from combat.fight.health import ALIVE, DYING, death_state
from combat.fight.initiative import initiative_outcomes, rolling_turns, start_fight
from combat.fight.logger import RecordingLogger
from combat.fight.outcome_triggers import resolve_outcome_triggers
from combat.fight.picked import picked_effect
from combat.fight.picker.pick_ranges import pick_attack_range
from combat.fight.picker.trigger_rows import row_uses, spell_row_slots
from combat.fight.resources import action_lack
from combat.fight.row_user import RowUser
from combat.fight.saves import EffectOption, OptionKind
from combat.fight.step import Step
from combat.fight.summoning import SummonPick
from combat.fight.trigger_answers import applies_nothing
from combat.fight.turn_passing import next_turn
from combat.lasting_effects.firings import HitFiring, TriggerChoice, TriggerRow, Uses
from combat.lasting_effects.outcomes import TriggerOutcome
from combat.lasting_effects.sides import on_party_side
from combat.simulation.tally import Tally, tallied
from combat.turns import Phase
from combat_effects.modifiers import AttackKind
from combat_effects.triggers import TriggerAim, TriggerEvent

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

FREE_TRIGGER_POLICY = (
    "a trigger on its owner's own attack roll that spends nothing is used on"
    " the enemy attacked, if it puts something on a creature, takes no"
    " Reaction, has no condition the core couldn't check and needs no"
    " concentration while its owner is concentrating (casting it would end"
    " the spell held); a Bonus Action it takes is spent with it, so it is"
    " declined on a turn whose Bonus Action is spent already (Ensnaring"
    " Strike, Paladin's Smite after Rage or Divine Favor), and so is a"
    " second one offered with the same attack"
)
SPENDING_TRIGGER_POLICY = (
    "such a trigger that spends a counted use (a feature's, a monster's"
    " limited action) or a spell slot (of its level or higher, Pact Magic"
    " too) is used the same way while at least half of them are left"
)
DECLINED_TRIGGER_POLICY = (
    "every other trigger offered is declined: one that spends what isn't"
    " counted (a monster's spell slot), answers what another creature did"
    " (Reactions), goes on its owner itself, on another creature or on its"
    " owner's side, puts nothing on a creature, needs concentration its"
    " owner is already giving or an action it has spent this turn, or has a"
    " condition the core couldn't check"
    " (an ally within 5 feet, Reckless Attack used this turn)"
)
SUMMON_POLICY = "a summon spell makes the first creature it offers"
OUT_OF_POLICY = "nothing is used that its user is out of"
TIES_POLICY = (
    "a tie on Initiative goes to the higher Dexterity modifier, then to"
    " whoever is listed first"
)
# What a trigger the simulation uses comes with: its owner's own attack
# roll (a weapon's mastery, Sneak Attack), never what another creature did,
# which a monster's row doesn't say takes its Reaction.
OWN_ATTACK_EVENTS = (TriggerEvent.HIT, TriggerEvent.MISS, TriggerEvent.HIT_OR_MISS)
# SimulationAsker's policies, as a report lists them.
ASKER_POLICIES = (
    FREE_TRIGGER_POLICY,
    SPENDING_TRIGGER_POLICY,
    DECLINED_TRIGGER_POLICY,
    SUMMON_POLICY,
    OUT_OF_POLICY,
    TIES_POLICY,
)


def accepts_trigger(firing: HitFiring) -> bool:
    """Whether a fight with no GM uses `firing` when the core offers it:
    by FREE_TRIGGER_POLICY, a row that spends nothing; by
    SPENDING_TRIGGER_POLICY, a row with at least half of what it spends
    left (counted_resource). Either only when it comes with its owner's own
    attack roll (OWN_ATTACK_EVENTS), goes on the enemy attacked, puts
    something on a creature, takes no Reaction, has no condition the core
    couldn't check (`firing.why` is empty; what it says isn't read),
    doesn't need concentration while its owner is concentrating, and takes
    no action its owner has spent this turn (resources.py's action_lack: a
    Bonus Action the turn used already). Anything
    else is declined (DECLINED_TRIGGER_POLICY), among them a row that
    spends something with no count, or none at most."""
    row = firing.row
    option = row.option
    if not isinstance(option, EffectOption) or applies_nothing(option):
        return False
    if row.trigger.event not in OWN_ATTACK_EVENTS or firing.why:
        return False
    if row.takes_reaction or row.trigger.aim is not TriggerAim.TARGET:
        return False
    if on_party_side(firing.target) == on_party_side(firing.owner):
        return False
    if needs_concentration_held(option, firing.owner):
        return False
    if action_lack(firing.owner, row.action) is not None:
        return False
    if not row.costs:
        return True
    return has_half_left(counted_resource(row))


def counted_resource(row: TriggerRow) -> Uses | None:
    """What a row that costs something spends, counted: its own uses (a
    feature's, a monster's limited action), or for a spell's row the slots
    that can pay for it. None when it has neither (a monster's spell)."""
    if row.uses is not None:
        return row.uses
    return row.slots


def can_spend_on(char: dict, option: EffectOption) -> bool:
    """Whether the spending rule lets char use its picker row `option`, as
    accepts_trigger judges a triggered row: one that spends nothing (a
    cantrip too) always; one that spends its own counted uses (a feature's,
    a carried consumable's, a monster's limited action), or else a spell
    slot, while at least half of them are left (has_half_left)."""
    uses = row_uses(char, option)
    if uses is not None:
        return has_half_left(uses)
    if not option.counts_uses or _is_cantrip(option):
        return True
    return has_half_left(spell_row_slots(char, option))


def _is_cantrip(option: EffectOption) -> bool:
    """Whether `option` casts a cantrip, which spends no spell slot."""
    return option.kind == OptionKind.SPELL and option.spell_level == 0


def has_half_left(counted: Uses | None) -> bool:
    """Whether at least half of what a row spends is left: never with no
    count (None) or none at most."""
    if counted is None or counted.most == 0:
        return False
    return counted.left >= counted.most / 2


def needs_concentration_held(option: EffectOption, owner: dict) -> bool:
    """Whether using `option` would end a spell its owner is concentrating
    on: it needs concentration, and its owner is concentrating already."""
    return option.concentration and is_concentrating(owner)


@dataclass
class SimulationAsker:
    """The Asker of a fight with no GM, answering by the *_POLICY rules:
    go_ahead_anyway always says no (OUT_OF_POLICY), and keeps what was
    refused in `refused`, by what it was ("Cast Fireball"); answer_triggers
    uses the firings accepts_trigger accepts (the *_TRIGGER_POLICY rules),
    but for one taking an action another it uses takes already, and
    declines the rest, kept in `accepted` and `declined` by row name
    (one accepted that the core then can't pay for is dropped by the core
    without asking, so it isn't in `refused`);
    pick_summon takes the first pick (SUMMON_POLICY); order_ties keeps
    each tie in the order asked, which never happens with ask_ties off
    (TIES_POLICY: the core orders it by Dexterity)."""

    refused: Counter[str] = field(default_factory=Counter)
    declined: Counter[str] = field(default_factory=Counter)
    accepted: Counter[str] = field(default_factory=Counter)

    def go_ahead_anyway(self, char: dict, doing: str, missing: list[str]) -> bool:
        self.refused[doing] += 1
        return False

    def answer_triggers(self, firings: list[HitFiring]) -> TriggerChoice:
        used: list[HitFiring] = []
        for firing in firings:
            if accepts_trigger(firing) and not _action_taken(firing, used):
                used.append(firing)
                self.accepted[firing.row.name] += 1
            else:
                self.declined[firing.row.name] += 1
        return TriggerChoice(apply=tuple(used))

    def pick_summon(self, picks: list[SummonPick]) -> SummonPick | None:
        return picks[0]

    def order_ties(self, ties: list[InitiativeTie]) -> list[InitiativeTie] | None:
        return ties


def _action_taken(firing: HitFiring, used: list[HitFiring]) -> bool:
    """Whether one of the firings `used` already takes the action `firing`
    takes from the same owner (two Bonus Action triggers on one hit): the
    core would apply the first and drop the second."""
    if firing.row.action is None:
        return False
    for other in used:
        if other.owner is firing.owner and other.row.action == firing.row.action:
            return True
    return False


@dataclass
class SimulationHooks(RowUser):
    """The ApplyHooks of a simulated fight: a triggered row is used as the
    Use / Cast dialog would apply it picked and left as it is (RowUser),
    with SETTINGS, and counted in `tally`. Nothing is ever opened in the dialog, since
    SimulationAsker opens none."""

    settings: DamageSettings = SETTINGS
    tally: Tally = field(default_factory=Tally)

    def use_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None,
        ticked: tuple[int, ...],
    ) -> bool:
        """RowUser's, with what it comes to counted in tally."""
        ask = self.settings.ask_triggers
        with tallied(self.step, self, self.tally, owner, [target], ask=ask):
            return super().use_row(owner, target, option, answers, ticked)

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


# How far away an attack on a dying creature is made from, in feet, with no
# map to say: a melee one from beside it, a ranged one from a distance.
MELEE_FROM_FT = 5
RANGED_FROM_FT = 30


@dataclass(frozen=True)
class AttackDistance:
    """How far attacker is from target, in feet, for the attack being made."""

    attacker: dict
    target: dict
    feet: int


@dataclass
class UnmappedFight(Fight):
    """A Fight with no map, told how far away the attack being made comes from
    (attack_distance, while use_row uses a row on a dying creature), for the
    core's rules that ask: an Unconscious creature is dealt a Critical Hit by
    any hit from within 5 feet. Every other distance is unknown."""

    attack_distance: AttackDistance | None = None

    def distance_ft(self, attacker: dict | None, target: dict | None) -> int | None:
        known = self.attack_distance
        if known is None:
            return None
        if attacker is known.attacker and target is known.target:
            return known.feet
        return None


@dataclass
class SimulatedFight:
    """One fight being simulated: the fight, the SimulationAsker answering for
    it, its Step (of these two, with a RecordingLogger), its hooks, what the
    core left for the GM that nobody did, counted by the kind of prompt it was
    (an Opportunity Attack, a kept area's button, a trigger with a turn), and
    the rows used as a turn's Bonus Action, before its Action or after it
    (take_turn's bonus_action and bonus_action_after), by name."""

    fight: UnmappedFight
    asker: SimulationAsker = field(default_factory=SimulationAsker)
    step: Step = field(init=False)
    hooks: SimulationHooks = field(init=False)
    not_simulated: Counter[type] = field(default_factory=Counter)
    bonus_actions_used: Counter[str] = field(default_factory=Counter)

    def __post_init__(self):
        self.step = Step(self.fight, RecordingLogger(), self.asker)
        self.hooks = SimulationHooks(self.step)


# What the creature given (one whose turn it is, and up) uses, chosen once
# the turn's Death Saving Throws are made: a RowUse with it as the user, or
# None to use nothing. Tactics are Choices.
Choice = Callable[[SimulatedFight, dict], RowUse | None]


def new_fight(combatants: list[dict]) -> SimulatedFight:
    """A fight of `combatants` (setup.py's fresh_combatants), not started:
    on the Initiative screen."""
    return SimulatedFight(
        UnmappedFight(characters=list(combatants), phase=Phase.INITIATIVE)
    )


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


def take_turn(
    sim: SimulatedFight,
    choose: Choice,
    *,
    next_attack: Choice | None = None,
    bonus_action: Choice | None = None,
    bonus_action_after: Choice | None = None,
):
    """The turn that's now is played, then passes: each dying creature in it
    (its initiative group, or the one creature) makes its Death Saving Throw
    (death_saves.py's roll_death_save); then, in turn order, each one that
    is up and still in the turn order (a dying creature that rolled a 20 is
    up and acts) is asked by `bonus_action`, if given, what it uses as its
    Bonus Action, then by `choose` what it uses with the rest of its turn,
    then by `next_attack`, if given, over and over until it answers None, what
    it makes as each further attack of that (a Multiattack's),
    then by `bonus_action_after`, if given, what it uses as its Bonus Action
    once that's done (the core refuses it one it has spent). Each answer is
    used (use_row) and settled before the next is asked, and a Bonus Action
    used is counted in sim.bonus_actions_used; a ValueError when an answer
    has another creature as the user.
    Then the turn passes, as the GM's Next passes it, unless it passed
    already: one of its creatures left the fight on it (settle)."""
    group = list(sim.fight.current_turn_group())
    for char in group:
        if death_state(char) == DYING:
            roll_death_save(sim.step, char)
    if settle(sim):
        return
    for actor in group:
        if bonus_action is not None:
            _use_bonus_action(sim, bonus_action, actor)
            if settle(sim):
                return
        use = _chosen(sim, choose, actor)
        if use is not None:
            use_row(sim, use)
            if settle(sim):
                return
        while next_attack is not None:
            attack = _chosen(sim, next_attack, actor)
            if attack is None:
                break
            use_row(sim, attack)
            if settle(sim):
                return
        if bonus_action_after is not None:
            _use_bonus_action(sim, bonus_action_after, actor)
            if settle(sim):
                return
    pass_turn(sim)


def _use_bonus_action(sim: SimulatedFight, choose: Choice, actor: dict):
    """What `choose` has actor use as its Bonus Action is used, and counted
    if the core applied it."""
    bonus = _chosen(sim, choose, actor)
    if bonus is not None and use_row(sim, bonus) is not None:
        sim.bonus_actions_used[bonus.option.name] += 1


def _chosen(sim: SimulatedFight, choose: Choice, actor: dict) -> RowUse | None:
    """What `choose` has actor use: None, without asking, when actor isn't
    up or has left the turn order; a ValueError when the answer has another
    creature as the user."""
    if death_state(actor) != ALIVE or not _in_turn_order(sim, actor):
        return None
    use = choose(sim, actor)
    if use is not None and use.user is not actor:
        raise ValueError(f"{actor['name']}'s choice has {use.user['name']} as its user")
    return use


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
    settle.

    On a dying creature, it's used from as far away as attacks_from_ft says."""
    effect = picked_effect(use.option, sim.hooks.last_save, owner=use.user)
    if effect is None:
        return None
    targets = [use.user] if goes_on_its_user(effect) else list(use.targets)
    if len(targets) == 1 and death_state(targets[0]) == DYING:
        sim.fight.attack_distance = AttackDistance(
            use.user, targets[0], attacks_from_ft(use.option, use.user)
        )
    try:
        with tallied(
            sim.step,
            sim.hooks,
            sim.hooks.tally,
            use.user,
            targets,
            ask=SETTINGS.ask_triggers,
        ):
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
    finally:
        sim.fight.attack_distance = None


def attacks_from_ft(option: EffectOption, user: dict) -> int:
    """How far away user makes `option`'s attack on a dying creature from: one
    that can only be ranged (a Shortbow, Scorching Ray) from RANGED_FROM_FT,
    any other from MELEE_FROM_FT: one that can be either (a Dagger) is made in
    melee, and so is one whose range can't be told."""
    if option.delivery == AttackKind.RANGED:
        return RANGED_FROM_FT
    reach = pick_attack_range(option, user)
    if reach is not None and reach.reach_ft is None and reach.normal_ft is not None:
        return RANGED_FROM_FT
    return MELEE_FROM_FT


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
