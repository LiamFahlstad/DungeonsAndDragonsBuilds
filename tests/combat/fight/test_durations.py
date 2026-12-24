"""What runs out as a turn passes, without the combat window
(combat/fight/durations.py): a feature's timer, an effect's duration and a
spell's timer, logged through a RecordingLogger.

Expected values are the 2024 rules: a round is 6 seconds (Player's
Handbook, Combat: "each round represents about 6 seconds"), so 1 minute is
10 rounds; Bladesong "lasts for 1 minute"; Ray of Frost reduces Speed
"until the start of your next turn"; Bless is "Concentration, up to 1
minute", and a spell that ends ends its Concentration."""

from combat.fight.asker import ScriptedAsker
from combat.fight.durations import (
    tick_effect_durations,
    tick_feature_timers,
    tick_spell_timers,
)
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.spells import active_spell_record
from combat.fight.step import Step, StepResult
from combat.lasting_effects.active_effects import (
    UntilTurn,
    duration_entry,
    link_concentration,
    set_duration,
)
from combat.turns import Phase
from combat_effects.combat_effect import TurnEdge, TurnOf

ONE_MINUTE = 60


def _creature(name: str, *conditions: str) -> dict:
    return {"name": name, "hp": 20, "max_hp": 20, "conditions": list(conditions)}


def _step(*chars: dict) -> Step:
    """A fight of chars in that order, on the first one's turn."""
    fight = Fight(
        characters=list(chars), initiative_order=list(chars), phase=Phase.COMBAT
    )
    return Step(fight, RecordingLogger(), ScriptedAsker())


def _texts(step: Step) -> list[str]:
    logger = step.logger
    assert isinstance(logger, RecordingLogger)
    return logger.texts


def test_a_one_minute_feature_expires_as_the_eleventh_round_begins():
    """Bladesong lasts 1 minute: 10 rounds. It's still on after 9 new
    rounds, and the 10th ends it, logged."""
    wizard = _creature("Wizard")
    wizard["active_features"] = [{"name": "Bladesong", "time_left": ONE_MINUTE}]
    step = _step(wizard)

    for _ in range(9):
        tick_feature_timers(step)
    assert [e["name"] for e in wizard["active_features"]] == ["Bladesong"]
    assert _texts(step) == []

    tick_feature_timers(step)

    assert wizard["active_features"] == []
    assert _texts(step) == ["Wizard's Bladesong expires"]
    assert step.result.all_cards


def test_an_effect_until_the_start_of_its_sources_next_turn_ends_then():
    """Ray of Frost, cast on the Wizard's turn, slows the Goblin "until the
    start of your next turn": the Goblin's own turn passing leaves it on,
    and the Wizard's turn starting ends it."""
    wizard, goblin = _creature("Wizard"), _creature("Goblin", "Ray of Frost")
    until = UntilTurn(TurnEdge.START, TurnOf.SOURCE)
    set_duration(
        goblin, "Ray of Frost", duration_entry(until, "Wizard", "Goblin", ["Wizard"])
    )
    step = _step(wizard, goblin)

    tick_effect_durations(step, [wizard], [goblin], new_round=False)
    assert goblin["conditions"] == ["Ray of Frost"]

    tick_effect_durations(step, [goblin], [wizard], new_round=True)

    assert goblin["conditions"] == []
    assert _texts(step)[0] == "Goblin's Ray of Frost expires"
    assert any(c is goblin for c in step.result.changed)


def test_each_ending_is_shown_before_the_next_is_logged():
    """Ray of Frost on two Goblins ends for both as the Wizard's turn
    starts. Each ending is handed to the window as it comes, so what it
    says shows before the next ending's line is logged."""
    wizard = _creature("Wizard")
    goblins = [_creature(f"Goblin {n}", "Ray of Frost") for n in (1, 2)]
    until = UntilTurn(TurnEdge.START, TurnOf.SOURCE)
    for goblin in goblins:
        entry = duration_entry(until, "Wizard", goblin["name"], ["Wizard"])
        set_duration(goblin, "Ray of Frost", entry)
    logger = RecordingLogger()
    endings_logged_when_shown: list[int] = []

    def shows(result: StepResult) -> str:
        endings_logged_when_shown.append(
            sum(text.endswith("expires") for text in logger.texts)
        )
        return ""

    fight = Fight(
        characters=[wizard, *goblins],
        initiative_order=[wizard, *goblins],
        phase=Phase.COMBAT,
    )
    step = Step(fight, logger, ScriptedAsker(), shows=shows)

    tick_effect_durations(step, [goblins[1]], [wizard], new_round=True)

    assert [g["conditions"] for g in goblins] == [[], []]
    assert endings_logged_when_shown == [1, 2]


def test_a_spell_counts_down_on_its_casters_turn_and_ends_its_concentration():
    """Bless, cast on the Cleric's turn, lasts 1 minute: 10 of the Cleric's
    turns. Another's turn starting doesn't count; the 10th of the Cleric's
    ends it, its badge comes off the Fighter, and the Cleric no longer
    concentrates."""
    cleric = _creature("Cleric", "Concentrating")
    fighter = _creature("Fighter", "Bless")
    applied = [{"target": "Fighter", "condition": "Bless"}]
    cleric["active_spells"] = [
        active_spell_record("Bless", ONE_MINUTE, True, applied, "Cleric")
    ]
    link_concentration(fighter, "Bless", "Cleric")
    step = _step(cleric, fighter)

    tick_spell_timers(step, [fighter], new_round=False)
    assert cleric["active_spells"][0]["time_left"] == ONE_MINUTE
    for _ in range(9):
        tick_spell_timers(step, [cleric], new_round=True)
    assert [e["name"] for e in cleric["active_spells"]] == ["Bless"]
    assert fighter["conditions"] == ["Bless"]

    tick_spell_timers(step, [cleric], new_round=True)

    assert cleric["active_spells"] == []
    assert fighter["conditions"] == []
    assert cleric["conditions"] == []
    texts = _texts(step)
    assert texts[0] == "Cleric's Bless expires"
    assert texts[-1] == "Cleric is no longer concentrating"
    assert step.result.all_cards


def test_no_spell_due_this_turn_redraws_nothing():
    """A turn passing to one whose spell isn't timed on it changes no card."""
    cleric, fighter = _creature("Cleric"), _creature("Fighter")
    cleric["active_spells"] = [
        active_spell_record("Bless", ONE_MINUTE, False, [], "Cleric")
    ]
    step = _step(cleric, fighter)

    tick_spell_timers(step, [fighter], new_round=False)

    assert not step.result.all_cards
    assert _texts(step) == []
