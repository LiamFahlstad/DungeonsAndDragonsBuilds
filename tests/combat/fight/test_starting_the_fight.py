"""Rolling Initiative and starting the fight without the combat window
(combat/fight/initiative.py), logged through a RecordingLogger.

Expected values come from the 2024 rules: "Initiative determines the order
of turns during combat", each combatant making a Dexterity check, a d20 plus
its Dexterity modifier (Alert adds its Proficiency Bonus too); the turns go
from the highest total to the lowest. On a tie the GM decides the order
(tied characters' players say theirs), so the GM is asked about every tie
at once. With the setting ask_initiative_ties off the window decides
instead, the higher Dexterity modifier first: that's the setting's, not
the rules'. The GM rolls once for a group of identical monsters (an
initiative group), which takes its turn together. A player's summon that takes its turn right
after its owner's doesn't roll; one that rolls its own does. Rolling
Initiative is what Uncanny Metabolism and Superior Inspiration answer, for
everyone in the fight."""

import random

from combat.fight.asker import ScriptedAsker
from combat.fight.combatant import INITIATIVE_EXTRA_KEY
from combat.fight.fight import (
    INITIATIVE_KEY,
    Fight,
    RolledTurn,
    roll_initiative,
)
from combat.fight.initiative import (
    initiative_outcomes,
    rolling_turns,
    start_fight,
    turn_order,
)
from combat.fight.logger import RecordingLogger
from combat.fight.step import Step
from combat.fight.summoning import TURN_KEY, SummonTurn
from combat.lasting_effects.outcomes import InitiativeOutcome
from combat.lasting_effects.sides import SUMMON_OF_KEY
from combat.turns import Phase


def _creature(name: str, dex: int = 10, **extra) -> dict:
    return {"name": name, "Ability Scores": {"DEX": dex}, **extra}


def _player(name: str, dex: int = 10) -> dict:
    return _creature(name, dex, _is_player=True)


def _summon(name: str, owner: str, **extra) -> dict:
    return _creature(name, **{SUMMON_OF_KEY: owner, **extra})


def _step(*chars: dict, asker: ScriptedAsker | None = None) -> Step:
    fight = Fight(characters=list(chars), phase=Phase.INITIATIVE)
    return Step(fight, RecordingLogger(), asker or ScriptedAsker())


def _names(chars: list[dict]) -> list[str]:
    return [c["name"] for c in chars]


def _lines(step: Step) -> list[str]:
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    return logger.texts


def test_roll_is_a_d20_plus_the_dexterity_modifier_and_alert(monkeypatch):
    monkeypatch.setattr(random, "randint", lambda a, b: 12 if (a, b) == (1, 20) else 0)
    assert roll_initiative(_creature("Hanna", dex=16)) == 15
    assert roll_initiative(_creature("Alert", dex=8, **{INITIATIVE_EXTRA_KEY: 2})) == 13


def test_turns_go_from_the_highest_total_to_the_lowest():
    a, b, c = _creature("A"), _creature("B"), _creature("C")
    asker = ScriptedAsker()
    step = _step(a, b, c, asker=asker)
    rolled = [RolledTurn([a], 8), RolledTurn([b], 19), RolledTurn([c], 12)]
    assert start_fight(step, rolled, ask_ties=True)
    fight = step.fight
    assert _names(fight.initiative_order) == ["B", "C", "A"]
    assert _names(fight.characters) == ["B", "C", "A"]
    assert asker.asked_ties == []  # no tie, nothing asked


def test_everyone_keeps_their_total():
    a, b = _creature("A"), _creature("B")
    start_fight(_step(a, b), [RolledTurn([a], 8), RolledTurn([b], 19)], ask_ties=True)
    assert (a[INITIATIVE_KEY], b[INITIATIVE_KEY]) == (8, 19)


def test_the_gm_orders_a_tie():
    a, b, c, d = (_creature(n) for n in "ABCD")
    asker = ScriptedAsker(tie_order=["C", "B"])
    step = _step(a, b, c, d, asker=asker)
    rolled = [
        RolledTurn([a], 15),
        RolledTurn([b], 10),
        RolledTurn([c], 10),
        RolledTurn([d], 20),
    ]
    assert start_fight(step, rolled, ask_ties=True)
    assert asker.asked_ties == [[(10, ["B", "C"])]]
    assert _names(step.fight.initiative_order) == ["D", "A", "C", "B"]


def test_each_tie_is_asked_in_one_question():
    a, b, c, d = (_creature(n) for n in "ABCD")
    asker = ScriptedAsker(tie_order=["B", "D"])
    rolled = [
        RolledTurn([a], 15),
        RolledTurn([b], 15),
        RolledTurn([c], 10),
        RolledTurn([d], 10),
    ]
    order = turn_order(asker, rolled, ask_ties=True)
    assert order is not None
    assert [(t.unit[0]["name"], t.total) for t in order] == [
        ("B", 15),
        ("A", 15),
        ("D", 10),
        ("C", 10),
    ]
    assert asker.asked_ties == [[(15, ["A", "B"]), (10, ["C", "D"])]]


def test_going_back_from_the_tie_break_leaves_the_fight_unstarted():
    a, b = _creature("A"), _creature("B")
    step = _step(a, b, asker=ScriptedAsker(ties_go_back=True))
    started = start_fight(
        step, [RolledTurn([a], 10), RolledTurn([b], 10)], ask_ties=True
    )
    fight = step.fight
    assert not started
    assert fight.phase is Phase.INITIATIVE
    assert fight.initiative_order == []
    assert _lines(step) == []
    assert (a[INITIATIVE_KEY], b[INITIATIVE_KEY]) == (10, 10)


def test_without_asking_the_higher_dexterity_goes_first():
    slow, quick, also_slow = (
        _creature("Slow", 8),
        _creature("Quick", 18),
        _creature("Also Slow", 8),
    )
    clumsy = _creature("Clumsy", 6)  # a higher total beats any Dexterity
    asker = ScriptedAsker()
    rolled = [
        RolledTurn([slow], 12),
        RolledTurn([quick], 12),
        RolledTurn([also_slow], 12),
        RolledTurn([clumsy], 15),
    ]
    order = turn_order(asker, rolled, ask_ties=False)
    assert order is not None
    # Equal Dexterity keeps the Initiative screen's order.
    assert [t.unit[0]["name"] for t in order] == [
        "Clumsy",
        "Quick",
        "Slow",
        "Also Slow",
    ]
    assert asker.asked_ties == []


def test_a_group_rolls_once_and_takes_its_turn_together():
    hanna = _player("Hanna")
    wolves = [_creature(f"Wolf {i}", initiative_group="Wolves") for i in (1, 2)]
    step = _step(wolves[0], hanna, wolves[1])
    turns = rolling_turns(step.fight)
    assert turns == [wolves, [hanna]]
    start_fight(step, [RolledTurn(wolves, 7), RolledTurn([hanna], 14)], ask_ties=True)
    assert _names(step.fight.initiative_order) == ["Hanna", "Wolf 1", "Wolf 2"]


def test_a_summon_goes_right_after_its_owner():
    hanna, orc = _player("Hanna"), _creature("Orc")
    spirit = _summon("Hanna's Spirit", "Hanna")
    step = _step(spirit, orc, hanna)
    assert rolling_turns(step.fight) == [[orc], [hanna]]
    start_fight(step, [RolledTurn([orc], 15), RolledTurn([hanna], 9)], ask_ties=True)
    assert _names(step.fight.initiative_order) == ["Orc", "Hanna", "Hanna's Spirit"]
    assert _names(step.fight.characters) == ["Orc", "Hanna", "Hanna's Spirit"]


def test_a_summon_rolling_its_own_initiative_rolls_like_a_monster():
    hanna, orc = _player("Hanna"), _creature("Orc")
    steed = _summon("Steed", "Hanna", **{TURN_KEY: SummonTurn.OWN_INITIATIVE.value})
    step = _step(hanna, steed, orc)
    assert rolling_turns(step.fight) == [[hanna], [steed], [orc]]
    rolled = [RolledTurn([hanna], 9), RolledTurn([steed], 18), RolledTurn([orc], 3)]
    start_fight(step, rolled, ask_ties=True)
    assert _names(step.fight.initiative_order) == ["Steed", "Hanna", "Orc"]


def test_the_first_turn_starts_with_its_line():
    a, b = _creature("A"), _creature("B")
    step = _step(a, b)
    start_fight(step, [RolledTurn([a], 3), RolledTurn([b], 17)], ask_ties=True)
    fight = step.fight
    assert (fight.phase, fight.current_turn_idx, fight.round_number) == (
        Phase.COMBAT,
        0,
        1,
    )
    assert _lines(step) == ["It's B's turn"]
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    assert [line.public for line in logger.lines] == [False]


def test_everyone_in_the_turn_order_rolled_initiative():
    hanna, orc = _player("Hanna"), _creature("Orc")
    spirit = _summon("Hanna's Spirit", "Hanna")
    step = _step(hanna, spirit, orc)
    start_fight(step, [RolledTurn([hanna], 9), RolledTurn([orc], 15)], ask_ties=True)
    assert initiative_outcomes(step.fight) == [
        InitiativeOutcome(orc),
        InitiativeOutcome(hanna),
        InitiativeOutcome(spirit),
    ]
