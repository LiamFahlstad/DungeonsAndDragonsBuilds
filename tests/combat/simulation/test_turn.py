"""One simulated fight, turn by turn, through the fight core
(combat/simulation/turn.py), with the dice fixed.

Expected values come from the 2024 rules: Initiative is a d20 plus the
Dexterity modifier, the turns going from the highest total down (a tie,
with nobody to ask, by the simulator's TIES_POLICY: the higher Dexterity
modifier); an attack roll hits when its total is at least the target's
Armor Class, and the hit deals its damage dice plus its modifier (Goblin
Warrior's Scimitar: +4 to hit, 1d6 + 2 Slashing); Second Wind (a Bonus
Action) heals its Fighter alone, 1d10 plus its Fighter level; a player
character who starts its turn at 0 Hit Points makes a Death Saving Throw,
10 or higher a success, three successes making it Stable, and a 20 makes it
regain 1 Hit Point, so it's up and takes its turn. Which offered
trigger the simulation uses is its own *_TRIGGER_POLICY rules. A creature
has one Bonus Action a turn: Rage is one (on its Barbarian, for 10 minutes),
so is Divine Favor (on its Paladin, for 1 minute: its weapon hits deal 1d4
Radiant more), and so is Paladin's Smite's free Divine Smite after a melee
hit (2d8 Radiant); a Longsword in a Strength 18 hand deals 1d8 + 4."""

import random
from collections.abc import Iterator
from dataclasses import replace

import pytest

from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder as Ymira,
)
from builds.characters.y2024_fighter_champion_osric_ironheart import (
    Y2024FighterChampionOsricIronheartCharacterBuilder as Osric,
)
from builds.characters.y2024_paladin_devotion_edmund import (
    Y2024PaladinDevotionEdmundCharacterBuilder as Edmund,
)
from combat.encounters.config import CombatantSpec, EncounterSpec
from combat.fight.health import STABLE, death_state
from combat.fight.new_combatant import combatant_from_character
from combat.fight.new_combatant import combatant_from_stat_block
from combat.fight.picker.effect_options import effect_options
from combat.fight.saves import EffectOption, OptionKind
from combat.fight.summons import remove_from_fight
from combat.lasting_effects.firings import (
    HitFiring,
    TriggerMode,
    TriggerRow,
    Uses,
)
from combat.lasting_effects.outcomes import AttackOutcome
from combat.lasting_effects.sides import on_party_side
from combat.simulation.setup import FightSetup, fresh_combatants
from combat.simulation.turn import (
    RowUse,
    SimulatedFight,
    SimulationAsker,
    new_fight,
    start,
    take_turn,
)
from combat.turns import ActionCost
from combat_effects.triggers import CombatTrigger, TriggerAim, TriggerEvent
from content.monsters.cr_0.monsters import GoblinWarrior

# A level 4 Fighter: Second Wind heals 1d10 + 4. Built once, as the runs
# build the party once.
OSRIC = Osric().build()
# A Barbarian with 3 Rages; a Paladin with Paladin's Smite and 3 level 1
# spell slots.
YMIRA = Ymira().build()
EDMUND = Edmund().build()


def _fixed_dice(monkeypatch, d20: int):
    """Every d20 shows `d20`, every other die its highest face."""
    monkeypatch.setattr(
        random, "randint", lambda low, high: d20 if high == 20 else high
    )


def _goblin(name: str, dex: int = 14) -> dict:
    goblin = combatant_from_stat_block(GoblinWarrior())
    goblin["name"] = name
    goblin["Ability Scores"]["DEX"] = dex
    return goblin


def _player(name: str, *, hp: int, dex: int = 10) -> dict:
    """A player character with nothing to use: only the dict keys the turns
    read."""
    return {
        "name": name,
        "hp": hp,
        "max_hp": 30,
        "temp_hp": 0,
        "ac": 12,
        "_is_player": True,
        "conditions": ["Unconscious"] if hp == 0 else [],
        "Ability Scores": {"DEX": dex},
    }


def _row(char: dict, name: str) -> EffectOption:
    """char's picker row called `name`."""
    for _, options in effect_options(char):
        for option in options:
            if option.name == name:
                return option
    raise LookupError(f"{char['name']} has no row {name!r}")


def _nothing(sim: SimulatedFight, actor: dict) -> None:
    return None


def _uses(user: dict, option: EffectOption, *targets: dict):
    """The Choice that has user use `option` on targets when it's asked
    about user, and nothing else."""

    def choose(sim: SimulatedFight, actor: dict) -> RowUse | None:
        if actor is not user:
            return None
        return RowUse(user, option, targets)

    return choose


def _turn_name(sim: SimulatedFight) -> str | None:
    return sim.fight.current_turn_name()


def test_a_tie_on_initiative_goes_to_the_higher_dexterity(monkeypatch):
    # Slow (listed first) rolls 13 + 0, Quick 10 + 3: 13 each.
    d20s: Iterator[int] = iter([13, 10])
    monkeypatch.setattr(random, "randint", lambda low, high: next(d20s))
    slow, quick = _goblin("Slow", dex=10), _goblin("Quick", dex=16)
    sim = new_fight([slow, quick])
    start(sim)
    assert [c["name"] for c in sim.fight.initiative_order] == ["Quick", "Slow"]
    assert _turn_name(sim) == "Quick"


def test_a_given_row_lands_on_its_target(monkeypatch):
    # A d20 of 11: 11 + 4 = 15 hits Armor Class 12; the Scimitar's 1d6 + 2
    # at its highest face is 8.
    _fixed_dice(monkeypatch, 11)
    goblin = _goblin("Goblin", dex=14)
    hanna = _player("Hanna", hp=30)
    sim = new_fight([hanna, goblin])
    start(sim)
    assert _turn_name(sim) == "Goblin"
    take_turn(sim, _uses(goblin, _row(goblin, "Scimitar"), hanna))
    assert hanna["hp"] == 30 - 8
    assert _turn_name(sim) == "Hanna"


def test_each_creature_of_a_group_takes_its_turn(monkeypatch):
    # The Goblins share one initiative turn, and each makes its attack on
    # it: a d20 of 11 (11 + 4 = 15) hits Armor Class 12, for the
    # Scimitar's 1d6 + 2 at its highest face, 8 each.
    _fixed_dice(monkeypatch, 11)
    goblins = [_goblin("Goblin 1"), _goblin("Goblin 2")]
    for goblin in goblins:
        goblin["initiative_group"] = "Goblins"
    hanna = _player("Hanna", hp=30)
    sim = new_fight([hanna, *goblins])
    start(sim)
    assert sim.fight.current_turn_group() == goblins

    def scimitar_on_hanna(sim: SimulatedFight, actor: dict) -> RowUse:
        return RowUse(actor, _row(actor, "Scimitar"), (hanna,))

    take_turn(sim, scimitar_on_hanna)
    assert hanna["hp"] == 30 - 8 - 8
    assert _turn_name(sim) == "Hanna"


def test_a_creature_gone_from_the_fight_mid_turn_does_not_act(monkeypatch):
    _fixed_dice(monkeypatch, 11)
    first, second = _goblin("Goblin 1"), _goblin("Goblin 2")
    for goblin in (first, second):
        goblin["initiative_group"] = "Goblins"
    hanna = _player("Hanna", hp=30)
    sim = new_fight([hanna, first, second])
    start(sim)

    def first_sends_second_away(sim: SimulatedFight, actor: dict) -> RowUse | None:
        if actor is first:
            sim.fight.remove(second)
            return None
        return RowUse(actor, _row(actor, "Scimitar"), (hanna,))

    take_turn(sim, first_sends_second_away)
    assert hanna["hp"] == 30


def test_a_player_s_concentration_save_is_rolled_not_owed(monkeypatch):
    # The Scimitar hits for 8: a Constitution save against DC 10, and with
    # the d20 of 11 (+0) it's kept.
    _fixed_dice(monkeypatch, 11)
    goblin = _goblin("Goblin", dex=14)
    hanna = _player("Hanna", hp=30)
    hanna["conditions"] = ["Concentrating"]
    hanna["Ability Scores"]["CON"] = 10
    sim = new_fight([hanna, goblin])
    start(sim)
    take_turn(sim, _uses(goblin, _row(goblin, "Scimitar"), hanna))
    assert hanna["hp"] == 30 - 8
    assert "concentration_checks" not in hanna
    assert "Concentrating" in hanna["conditions"]


def test_a_miss_deals_nothing(monkeypatch):
    # A d20 of 5: 5 + 4 = 9 misses Armor Class 12.
    _fixed_dice(monkeypatch, 5)
    goblin = _goblin("Goblin")
    hanna = _player("Hanna", hp=30)
    sim = new_fight([hanna, goblin])
    start(sim)
    take_turn(sim, _uses(goblin, _row(goblin, "Scimitar"), hanna))
    assert hanna["hp"] == 30


def test_a_row_that_goes_on_its_user_ignores_the_targets(monkeypatch):
    _fixed_dice(monkeypatch, 10)
    osric = combatant_from_character(OSRIC)
    osric["hp"] = 10
    goblin = _goblin("Goblin", dex=10)
    goblin["hp"] = 3
    sim = new_fight([osric, goblin])
    start(sim)
    take_turn(sim, _uses(osric, _row(osric, "Second Wind"), goblin))
    assert osric["hp"] == 10 + 10 + 4
    assert goblin["hp"] == 3


def test_a_dying_character_makes_death_saving_throws_on_its_turns(monkeypatch):
    # Every d20 a 10: each Death Saving Throw succeeds.
    _fixed_dice(monkeypatch, 10)
    goblin = _goblin("Goblin", dex=14)
    kivi = _player("Kivi", hp=0, dex=10)
    sim = new_fight([kivi, goblin])
    start(sim)
    for expected in (1, 2, 3):
        take_turn(sim, _nothing)  # the Goblin's
        assert _turn_name(sim) == "Kivi"
        take_turn(sim, _nothing)
        assert kivi["death_saves_success"] == expected
    assert death_state(kivi) == STABLE


def test_a_20_on_a_death_save_lets_the_character_act(monkeypatch):
    _fixed_dice(monkeypatch, 20)
    osric = combatant_from_character(OSRIC)
    osric["hp"] = 0
    osric["conditions"].append("Unconscious")
    sim = new_fight([osric, _goblin("Goblin", dex=10)])
    start(sim)
    assert _turn_name(sim) == osric["name"]
    take_turn(sim, _uses(osric, _row(osric, "Second Wind")))
    assert osric["hp"] == 1 + 10 + 4


def test_a_dying_character_that_stays_dying_does_not_act(monkeypatch):
    # A d20 of 10 is a success, but no 20: still at 0 Hit Points, so
    # Unconscious, and the Choice isn't asked.
    _fixed_dice(monkeypatch, 10)
    osric = combatant_from_character(OSRIC)
    osric["hp"] = 0
    osric["conditions"].append("Unconscious")
    sim = new_fight([osric, _goblin("Goblin", dex=10)])
    start(sim)
    assert _turn_name(sim) == osric["name"]
    take_turn(sim, _uses(osric, _row(osric, "Second Wind")))
    assert osric["death_saves_success"] == 1
    assert osric["hp"] == 0


def test_a_choice_for_another_creature_is_refused(monkeypatch):
    _fixed_dice(monkeypatch, 11)
    goblin = _goblin("Goblin", dex=14)
    hanna = _player("Hanna", hp=30)
    sim = new_fight([hanna, goblin])
    start(sim)
    assert _turn_name(sim) == "Goblin"

    def hanna_acts(sim: SimulatedFight, actor: dict) -> RowUse:
        return RowUse(hanna, _row(goblin, "Scimitar"), (goblin,))

    with pytest.raises(ValueError, match="Goblin's choice has Hanna"):
        take_turn(sim, hanna_acts)


def test_a_creature_leaving_on_its_own_turn_is_removed(monkeypatch):
    # Initiative 13 (First), 11 (Hanna), 10 (Second).
    _fixed_dice(monkeypatch, 10)
    first, second = _goblin("First", dex=16), _goblin("Second", dex=10)
    hanna = _player("Hanna", hp=30, dex=12)
    sim = new_fight([hanna, first, second])
    start(sim)
    assert _turn_name(sim) == "First"
    remove_from_fight(sim.step, first)
    take_turn(sim, _nothing)
    assert all(c is not first for c in sim.fight.characters)
    assert all(c is not first for c in sim.fight.initiative_order)
    assert _turn_name(sim) == "Hanna"


def _containers(value: object, found: dict[int, object]):
    """Every list, dict and set inside value (itself included), by id."""
    if isinstance(value, (list, dict, set)):
        if id(value) in found:
            return
        found[id(value)] = value
        items = value.values() if isinstance(value, dict) else value
        for item in items:
            _containers(item, found)


def _attack_first_enemy(sim: SimulatedFight, actor: dict) -> RowUse | None:
    rows = [o for _, options in effect_options(actor) for o in options]
    attack = next((o for o in rows if o.name in ("Scimitar", "Longsword")), None)
    enemies = [
        c for c in sim.fight.characters if on_party_side(c) != on_party_side(actor)
    ]
    if attack is None or not enemies:
        return None
    return RowUse(actor, attack, (enemies[0],))


def test_two_fights_played_share_no_container(monkeypatch):
    _fixed_dice(monkeypatch, 15)
    setup = FightSetup(
        characters=[OSRIC],
        party_allies=[],
        ally_names=[],
        encounter=EncounterSpec(
            id="road",
            title="The Road",
            monsters=[CombatantSpec(GoblinWarrior, count=2)],
        ),
    )
    fights = [new_fight(fresh_combatants(setup)) for _ in range(2)]
    for sim in fights:
        start(sim)
        for _ in range(4):
            take_turn(sim, _attack_first_enemy)
    one: dict[int, object] = {}
    two: dict[int, object] = {}
    _containers(fights[0].fight.characters, one)
    _containers(fights[1].fight.characters, two)
    assert [one[i] for i in one.keys() & two.keys()] == []


# The trigger policies, on hand-built firings: Thum's row on a hit against
# an enemy Goblin, unless a test says otherwise. A row on its owner's own
# attack that only puts Prone on the creature hit, with no condition the
# core couldn't check, and spends nothing is used (FREE_TRIGGER_POLICY);
# one with counted uses is used while at least half of them are left, so 1
# of 2 is, 1 of 3 isn't (SPENDING_TRIGGER_POLICY); everything else is
# declined and counted.
THUM_ROWS_OWNER = {"name": "Thum", "_is_player": True}
AN_ENEMY = {"name": "Goblin"}
AN_ALLY = {"name": "Ymira", "_is_player": True}
PRONE = EffectOption(name="Topple", kind=OptionKind.WEAPON, condition="Prone")
ON_A_HIT = CombatTrigger(event=TriggerEvent.HIT)


def _firing(
    *,
    option: EffectOption = PRONE,
    trigger: CombatTrigger = ON_A_HIT,
    target: dict = AN_ENEMY,
    costs: bool = False,
    uses: Uses | None = None,
    slots: Uses | None = None,
    action: ActionCost | None = None,
    owner: dict = THUM_ROWS_OWNER,
    why: str = "",
) -> HitFiring:
    row = TriggerRow(
        name=option.name,
        trigger=trigger,
        option=option,
        costs=costs,
        uses=uses,
        slots=slots,
        action=action,
    )
    outcome = AttackOutcome(owner, target, True)
    return HitFiring(owner, target, row, TriggerMode.ASK, outcome, why=why)


def _answer(firing: HitFiring) -> SimulationAsker:
    """An Asker that has answered `firing` alone, which it used if its
    TriggerChoice applies it, and counted as used or declined."""
    asker = SimulationAsker()
    choice = asker.answer_triggers([firing])
    used = any(f is firing for f in choice.apply)
    assert used == (asker.accepted[firing.row.name] == 1)
    assert used != (asker.declined[firing.row.name] == 1)
    return asker


def test_a_trigger_that_spends_nothing_is_used_on_the_enemy_hit():
    assert _answer(_firing()).accepted == {"Topple": 1}


def test_a_monster_s_trigger_is_used_on_a_player_it_hit():
    firing = _firing(owner=AN_ENEMY, target=THUM_ROWS_OWNER)
    assert _answer(firing).accepted == {"Topple": 1}


def test_a_condition_the_core_could_not_check_is_declined():
    # Frenzy's Reckless Attack: the core doesn't know what was done this turn.
    unchecked = _firing(why="if you used Reckless Attack this turn")
    assert _answer(unchecked).declined == {"Topple": 1}


def test_a_trigger_that_answers_another_creature_is_declined():
    # A monster's Shield (2/Day) as it's hit: its row says no Reaction.
    hit_by = CombatTrigger(event=TriggerEvent.HIT_BY)
    assert _answer(_firing(trigger=hit_by)).declined == {"Topple": 1}


def test_a_trigger_with_half_its_uses_left_is_used():
    firing = _firing(costs=True, uses=Uses(left=1, most=2))
    assert _answer(firing).accepted == {"Topple": 1}


def test_a_trigger_with_less_than_half_its_uses_left_is_declined():
    firing = _firing(costs=True, uses=Uses(left=1, most=3))
    assert _answer(firing).declined == {"Topple": 1}


def test_a_trigger_with_a_feature_s_uses_counts_them_not_slots():
    # Uses 1 of 3 is under half, whatever slots the owner has left.
    firing = _firing(costs=True, uses=Uses(left=1, most=3), slots=Uses(2, 2))
    assert _answer(firing).declined == {"Topple": 1}


ENSNARING_STRIKE = EffectOption(
    name="Ensnaring Strike",
    kind=OptionKind.SPELL,
    condition="Restrained",
    concentration=True,
)
# Thum holding a concentration spell already.
CONCENTRATING_THUM = {**THUM_ROWS_OWNER, "conditions": ["Concentrating"]}


def test_a_spell_with_half_its_slots_left_is_used():
    firing = _firing(option=ENSNARING_STRIKE, costs=True, slots=Uses(2, 4))
    assert _answer(firing).accepted == {"Ensnaring Strike": 1}


def test_a_spell_with_less_than_half_its_slots_left_is_declined():
    firing = _firing(option=ENSNARING_STRIKE, costs=True, slots=Uses(1, 3))
    assert _answer(firing).declined == {"Ensnaring Strike": 1}


def test_a_spell_with_no_slots_counted_is_declined():
    # A monster's spell: its slots aren't tracked, so nothing to judge by.
    firing = _firing(option=ENSNARING_STRIKE, costs=True, slots=None)
    assert _answer(firing).declined == {"Ensnaring Strike": 1}


def test_a_spell_with_no_slots_at_most_is_declined():
    firing = _firing(option=ENSNARING_STRIKE, costs=True, slots=Uses(0, 0))
    assert _answer(firing).declined == {"Ensnaring Strike": 1}


def test_a_concentration_spell_is_declined_while_its_owner_concentrates():
    # Casting it would end the spell Thum holds, for a slot.
    firing = _firing(
        option=ENSNARING_STRIKE,
        costs=True,
        slots=Uses(4, 4),
        owner=CONCENTRATING_THUM,
    )
    assert _answer(firing).declined == {"Ensnaring Strike": 1}


def test_a_concentration_spell_is_used_while_its_owner_does_not_concentrate():
    firing = _firing(option=ENSNARING_STRIKE, costs=True, slots=Uses(4, 4))
    assert _answer(firing).accepted == {"Ensnaring Strike": 1}


def test_a_trigger_needing_no_concentration_is_used_while_its_owner_concentrates():
    firing = _firing(owner=CONCENTRATING_THUM)
    assert _answer(firing).accepted == {"Topple": 1}


def test_a_trigger_that_takes_a_reaction_is_declined():
    firing = _firing(action=ActionCost.REACTION)
    assert _answer(firing).declined == {"Topple": 1}


def test_a_trigger_aimed_at_another_creature_is_declined():
    leaps = CombatTrigger(event=TriggerEvent.HIT, aim=TriggerAim.ANOTHER)
    assert _answer(_firing(trigger=leaps)).declined == {"Topple": 1}


def test_a_trigger_on_an_ally_is_declined():
    assert _answer(_firing(target=AN_ALLY)).declined == {"Topple": 1}


def test_a_trigger_that_puts_nothing_on_a_creature_is_declined():
    push = EffectOption(name="Push", kind=OptionKind.WEAPON)
    assert _answer(_firing(option=push)).declined == {"Push": 1}


def test_each_firing_of_one_question_is_answered_by_itself():
    used = _firing()
    slot = _firing(option=replace(PRONE, name="Ensnaring Strike"), costs=True)
    asker = SimulationAsker()
    choice = asker.answer_triggers([used, slot])
    assert choice.apply == (used,)
    assert asker.accepted == {"Topple": 1}
    assert asker.declined == {"Ensnaring Strike": 1}


def test_a_trigger_taking_an_action_its_owner_has_spent_is_declined():
    spent = {**THUM_ROWS_OWNER, "action_uses": {ActionCost.BONUS_ACTION: 1}}
    assert _answer(_firing(action=ActionCost.BONUS_ACTION)).accepted == {"Topple": 1}
    declined = _answer(_firing(action=ActionCost.BONUS_ACTION, owner=spent)).declined
    assert declined == {"Topple": 1}


def _first(monkeypatch, char: dict, d20: int) -> tuple[SimulatedFight, dict]:
    """A fight of char (Dexterity 30, so its turn comes first) and a Goblin
    with 100 Hit Points, started, every d20 showing `d20`."""
    _fixed_dice(monkeypatch, d20)
    char["Ability Scores"]["DEX"] = 30
    goblin = _goblin("Goblin")
    goblin["hp"] = 100
    sim = new_fight([char, goblin])
    start(sim)
    assert _turn_name(sim) == char["name"]
    return sim, goblin


def test_the_bonus_action_is_used_before_the_rest_of_the_turn(monkeypatch):
    ymira = combatant_from_character(YMIRA)
    sim, _ = _first(monkeypatch, ymira, 10)
    raging_when_asked = []

    def notes_rage(sim: SimulatedFight, actor: dict) -> None:
        raging_when_asked.append("Rage" in actor["conditions"])

    take_turn(sim, notes_rage, bonus_action=_uses(ymira, _row(ymira, "Rage"), ymira))
    assert raging_when_asked == [True]
    assert sim.bonus_actions_used == {"Rage": 1}


def test_a_bonus_action_its_user_cannot_pay_for_is_not_counted(monkeypatch):
    # No Rage left: the core asks whether to go ahead anyway, and the
    # Asker says no (OUT_OF_POLICY).
    ymira = combatant_from_character(YMIRA)
    ymira["feature_uses_used"] = {"Rage": 3}
    sim, _ = _first(monkeypatch, ymira, 10)
    take_turn(sim, _nothing, bonus_action=_uses(ymira, _row(ymira, "Rage"), ymira))
    assert "Rage" not in ymira["conditions"]
    assert sim.bonus_actions_used == {}
    assert sum(sim.asker.refused.values()) == 1


def test_the_bonus_action_after_comes_once_the_rest_of_the_turn_is_done(monkeypatch):
    # The Goblin has lost Hit Points to the Maul when it's asked.
    ymira = combatant_from_character(YMIRA)
    sim, goblin = _first(monkeypatch, ymira, 18)
    asked_at = []

    def rages_after(sim: SimulatedFight, actor: dict) -> RowUse:
        asked_at.append(goblin["hp"])
        return RowUse(ymira, _row(ymira, "Rage"), (ymira,))

    attack = _uses(ymira, _row(ymira, "Maul"), goblin)
    take_turn(sim, attack, bonus_action_after=rages_after)
    assert len(asked_at) == 1 and asked_at[0] < 100
    assert "Rage" in ymira["conditions"]
    assert sim.bonus_actions_used == {"Rage": 1}


def test_one_bonus_action_a_turn_before_the_action_or_after_it(monkeypatch):
    # The one before spends it: the core refuses the one after.
    ymira = combatant_from_character(YMIRA)
    sim, _ = _first(monkeypatch, ymira, 10)
    rage = _uses(ymira, _row(ymira, "Rage"), ymira)
    take_turn(sim, _nothing, bonus_action=rage, bonus_action_after=rage)
    assert sim.bonus_actions_used == {"Rage": 1}


def test_a_creature_leaving_on_its_bonus_action_after_passes_one_turn(monkeypatch):
    # Leaving passes the turn to the next creature: it isn't passed again.
    ymira = combatant_from_character(YMIRA)
    _fixed_dice(monkeypatch, 10)
    ymira["Ability Scores"]["DEX"] = 30
    sim = new_fight([ymira, _goblin("Goblin 1", dex=16), _goblin("Goblin 2", dex=12)])
    start(sim)

    def leaves(sim: SimulatedFight, actor: dict) -> None:
        sim.step.result.leaving_on_own_turn.append(actor)

    take_turn(sim, _nothing, bonus_action_after=leaves)
    assert _turn_name(sim) == "Goblin 1"


SMITE = "Divine Smite (Paladin's Smite)"


def _edmund_hits(monkeypatch, *, divine_favor: bool) -> tuple[SimulatedFight, dict]:
    """Edmund's turn: Divine Favor first if `divine_favor`, then the
    Longsword on the Goblin (AC 15), whose d20 of 18 + 6 hits, every other
    die at its highest face."""
    edmund = combatant_from_character(EDMUND)
    sim, goblin = _first(monkeypatch, edmund, 18)
    bonus = _uses(edmund, _row(edmund, "Divine Favor"), edmund)
    take_turn(
        sim,
        _uses(edmund, _row(edmund, "Longsword"), goblin),
        bonus_action=bonus if divine_favor else None,
    )
    return sim, goblin


def test_a_trigger_s_bonus_action_is_declined_once_the_turn_used_it(monkeypatch):
    # Longsword 8 + 4 and Divine Favor's 4; no smite.
    sim, goblin = _edmund_hits(monkeypatch, divine_favor=True)
    assert sim.bonus_actions_used == {"Divine Favor": 1}
    assert sim.asker.declined[SMITE] == 1
    assert sim.asker.accepted[SMITE] == 0
    assert goblin["hp"] == 100 - (8 + 4 + 4)


def test_a_trigger_s_bonus_action_is_used_when_the_turn_left_it(monkeypatch):
    # Longsword 8 + 4 and the smite's 2d8, 16.
    sim, goblin = _edmund_hits(monkeypatch, divine_favor=False)
    assert sim.asker.accepted[SMITE] == 1
    assert goblin["hp"] == 100 - (8 + 4 + 16)


def test_a_second_trigger_taking_the_same_action_on_one_hit_is_declined():
    # One Bonus Action: of two triggers that each take it, the first offered
    # is used and the other declined; another owner's takes its own.
    first = _firing(action=ActionCost.BONUS_ACTION)
    second = _firing(option=replace(PRONE, name="Push"), action=ActionCost.BONUS_ACTION)
    asker = SimulationAsker()
    choice = asker.answer_triggers([first, second])
    assert choice.apply == (first,)
    assert asker.accepted == {"Topple": 1}
    assert asker.declined == {"Push": 1}
    other_owner = _firing(
        option=replace(PRONE, name="Push"),
        action=ActionCost.BONUS_ACTION,
        owner={"name": "Kivi", "_is_player": True},
    )
    assert SimulationAsker().answer_triggers([first, other_owner]).apply == (
        first,
        other_owner,
    )


def test_triggers_taking_no_action_are_all_used_on_one_hit():
    first = _firing()
    second = _firing(option=replace(PRONE, name="Push"))
    assert SimulationAsker().answer_triggers([first, second]).apply == (
        first,
        second,
    )
