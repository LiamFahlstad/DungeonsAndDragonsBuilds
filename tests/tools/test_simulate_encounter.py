"""tools/simulate_encounter.py: the report's lines from a hand-built Report,
the arguments as a Lineup, and one short run of the command."""

from collections import Counter

import pytest

from combat.simulation.tally import Stat
from combat.simulation.runner import NotSimulated, Outcome, Report
from combat.simulation.setup import Lineup
from combat.simulation.targets import FINISH_DYING_POLICY, SPARE_DYING_POLICY
from tools.simulate_encounter import lineup_from, main, make_parser, report_lines


def _report() -> Report:
    """Four fights: the party won three, the monsters one, in which both
    player characters died. Ann died once and dropped twice; Bo never did."""
    return Report(
        tactic="the test tactic",
        policies=("first policy", "second policy"),
        outcomes=Counter({Outcome.PARTY_WON: 3, Outcome.MONSTERS_WON: 1}),
        wipe_outs=1,
        deaths=Counter({"Ann": 1, "Bo": 0}),
        drops_to_0=Counter({"Ann": 2, "Bo": 0, "Goblin 1": 4}),
        stats={
            "Ann": Counter({Stat.DAMAGE_DEALT: 40, Stat.ATTACKS: 10, Stat.HITS: 6}),
            "Goblin 1": Counter({Stat.DAMAGE_TAKEN: 40, Stat.HELPED_UP: 2}),
        },
        rounds=[2, 4, 4, 6],
        bonus_actions_used=Counter({"Rage": 3, "Divine Favor": 5}),
        triggers_accepted=Counter({"Slow": 2, "Sneak Attack": 6}),
        not_simulated=NotSimulated(
            declined=Counter({"Topple": 3, "Sneak Attack": 5, "Frenzy": 3}),
            prompts=Counter({"OpportunityAttackPrompt": 2}),
            nothing_to_use=["Priest"],
            one_attack=["Hydra"],
        ),
    )


def _lines() -> list[str]:
    return report_lines(_report(), encounter="test_fight", seed=7)


def _words_of_line_starting(lines: list[str], start: str) -> list[str]:
    [line] = [line for line in lines if line.strip().startswith(start)]
    return line.split()


def _section(lines: list[str], title: str) -> list[str]:
    """The indented lines under `title`, up to the next line indented no
    deeper than it."""
    [at] = [i for i, line in enumerate(lines) if line.strip() == title]
    depth = len(lines[at]) - len(lines[at].lstrip())
    section = []
    for line in lines[at + 1 :]:
        if not line.strip() or len(line) - len(line.lstrip()) <= depth:
            break
        section.append(line.strip())
    return section


def test_the_statistics_are_damage_a_round_and_averages_a_fight():
    # 4 fights of 2 + 4 + 4 + 6 = 16 rounds: 40 damage is 2.5 a round and 10
    # a fight, 10 attacks 2.5, 6 hits 1.5, and 2 helped up 0.5.
    lines = _lines()
    [heads] = [line for line in lines if line.split()[:1] == ["DPR"]]
    table = lines[lines.index(heads) + 1 :]

    def row(name: str) -> dict[str, str]:
        [line] = [line for line in table[:2] if line.strip().startswith(name)]
        values = line.strip().removeprefix(name).split()
        names = heads.replace("Temp HP", "TempHP").replace("Helped up", "HelpedUp")
        return dict(zip(names.split(), values, strict=True))

    ann, goblin = row("Ann"), row("Goblin 1")
    assert ann["DPR"] == "2.5"
    assert ann["Dealt"] == "10.0"
    assert ann["Attacks"] == "2.5"
    assert ann["Hits"] == "1.5"
    assert ann["Taken"] == "0.0"
    assert goblin["DPR"] == "0.0"
    assert goblin["Taken"] == "10.0"
    assert goblin["HelpedUp"] == "0.5"


def test_a_monster_whose_multiattack_is_not_in_its_fields_is_named():
    title = "One attack a turn, its Multiattack not in its fields:"
    assert _section(_lines(), title) == ["Hydra"]
    none = _report()
    none.not_simulated.one_attack.clear()
    assert _section(report_lines(none, encounter="x", seed=1), title) == ["none"]


def test_the_header_names_the_batch_the_tactic_and_each_policy():
    lines = _lines()
    assert lines[0] == "Encounter: test_fight, 4 runs, seed 7"
    assert lines[1] == "Tactic: the test tactic"
    assert _section(lines, "Policies:") == ["- first policy", "- second policy"]


def test_outcomes_are_counts_and_percentages_of_the_runs():
    lines = _lines()
    assert _words_of_line_starting(lines, "the party won")[-2:] == ["3", "75.0%"]
    assert _words_of_line_starting(lines, "the monsters won")[-2:] == ["1", "25.0%"]
    assert _words_of_line_starting(lines, "timed out")[-2:] == ["0", "0.0%"]
    wipe_outs = _words_of_line_starting(lines, "every player character died")
    assert wipe_outs[-2:] == ["1", "25.0%"]


def test_rounds_are_the_mean_and_the_standard_deviation():
    # 2, 4, 4, 6: mean 4; deviations -2, 0, 0, 2, so the variance is 8 / 4 = 2,
    # and the standard deviation the square root of 2, 1.41.
    assert "Rounds: mean 4.0, standard deviation 1.4" in _lines()


def test_every_player_character_is_listed_with_deaths_and_drops_even_at_0():
    section = _section(
        _lines(), "Player characters (fights died in, times dropped to 0 Hit Points):"
    )
    assert [line.split() for line in section] == [
        ["Ann", "died", "1", "25.0%", "dropped", "to", "0", "2"],
        ["Bo", "died", "0", "0.0%", "dropped", "to", "0", "0"],
    ]


def test_the_other_combatants_are_those_who_are_not_player_characters():
    section = _section(_lines(), "Other combatants (times dropped to 0 Hit Points):")
    assert [line.split() for line in section] == [["Goblin", "1", "4"]]


def test_each_not_simulated_counter_is_sorted_highest_first_then_by_name():
    lines = _lines()
    assert _section(lines, "Triggers declined:") == [
        "5  Sneak Attack",
        "3  Frenzy",
        "3  Topple",
    ]
    assert _section(lines, "Prompts left for the GM:") == ["2  OpportunityAttackPrompt"]
    assert _section(lines, "Not used, out of what it spends:") == ["none"]
    assert _section(lines, "Nothing the tactic can use:") == ["Priest"]


def test_the_bonus_actions_used_are_sorted_highest_first():
    assert _section(_lines(), "Bonus Actions:") == ["5  Divine Favor", "3  Rage"]


def test_the_triggers_accepted_are_sorted_highest_first():
    assert _section(_lines(), "Triggers accepted:") == ["6  Sneak Attack", "2  Slow"]


def _lineup(*args: str) -> Lineup:
    parser = make_parser()
    return lineup_from(parser, parser.parse_args(["test_fight", *args]))


def test_leave_out_and_count_make_the_lineup():
    args = ["--leave-out", "Kivi", "--leave-out", "Thum"]
    args += ["--count", "Goblin Boss=1", "--count", "Worg=0"]
    lineup = _lineup(*args)
    assert lineup == Lineup(
        left_out=("Kivi", "Thum"), counts={"Goblin Boss": 1, "Worg": 0}
    )


def test_no_flags_make_the_encounter_as_it_is():
    assert _lineup() == Lineup()


@pytest.mark.parametrize(
    "count", ["Goblin", "=2", "Goblin=", "Goblin=two", "Goblin=1.5"]
)
def test_a_malformed_count_is_refused(count):
    with pytest.raises(SystemExit) as refused:
        _lineup("--count", count)
    assert refused.value.code == 2


def test_a_line_counted_twice_is_refused():
    with pytest.raises(SystemExit) as refused:
        _lineup("--count", "Worg=1", "--count", "Worg=2")
    assert refused.value.code == 2


@pytest.mark.parametrize("flag", ["--runs", "--round-limit", "--workers"])
def test_runs_the_round_limit_and_workers_must_be_at_least_1(flag):
    with pytest.raises(SystemExit) as refused:
        _lineup(flag, "0")
    assert refused.value.code == 2


def test_an_unknown_encounter_is_a_one_line_error(capsys):
    with pytest.raises(SystemExit) as refused:
        main(["no_such_encounter"])
    assert refused.value.code == 2
    assert "error: no encounter 'no_such_encounter'" in capsys.readouterr().err


def test_a_count_that_names_no_monster_line_is_a_one_line_error(capsys):
    with pytest.raises(SystemExit) as refused:
        main(["black_tongues_skirmish", "--count", "Nobody=1"])
    assert refused.value.code == 2
    err = capsys.readouterr().err
    assert "error: 'Nobody' names 0 of the encounter's monster lines" in err
    assert "Traceback" not in err


def test_a_left_out_name_that_matches_no_one_is_a_one_line_error(capsys):
    with pytest.raises(SystemExit) as refused:
        main(["black_tongues_skirmish", "--leave-out", "Nobody"])
    assert refused.value.code == 2
    err = capsys.readouterr().err
    # The message itself, not str() of the KeyError, which would quote it.
    assert "error: player 'Nobody' matches no one in the party" in err
    assert "Traceback" not in err


def test_one_run_of_an_encounter_prints_every_section(capsys):
    exit_code = main(["black_tongues_skirmish", "--count", "Accursed=0", "--runs", "1"])
    assert exit_code == 0
    printed = capsys.readouterr()
    for section in [
        "Encounter: black_tongues_skirmish, 1 runs, seed 1",
        "Outcomes:",
        "Rounds: mean",
        "Player characters (fights died in, times dropped to 0 Hit Points):",
        "Other combatants (times dropped to 0 Hit Points):",
        "Used:",
        "Bonus Actions:",
        "Triggers accepted:",
        "Not simulated:",
        "Nothing the tactic can use:",
    ]:
        assert section in printed.out
    assert "1/1 fights" in printed.err


def test_each_side_s_target_policy_is_an_option():
    args = make_parser().parse_args(["black_tongues_skirmish"])
    assert (args.monster_targets, args.party_targets) == ("weakest", "weakest")
    assert args.finish_dying
    flags = ["--monster-targets", "threat", "--party-targets", "random"]
    args = make_parser().parse_args(["black_tongues_skirmish", *flags])
    assert (args.monster_targets, args.party_targets) == ("threat", "random")


@pytest.mark.parametrize(
    "flag, policy",
    [
        ("--finish-dying", FINISH_DYING_POLICY),
        ("--no-finish-dying", SPARE_DYING_POLICY),
    ],
)
def test_finishing_the_dying_is_an_option(capsys, flag, policy):
    fight = ["black_tongues_skirmish", "--count", "Accursed=0", "--runs", "1"]
    assert main([*fight, flag]) == 0
    assert f"  - {policy}\n" in capsys.readouterr().out


def test_an_unknown_target_policy_is_refused(capsys):
    with pytest.raises(SystemExit) as refused:
        make_parser().parse_args(["black_tongues_skirmish", "--party-targets", "best"])
    assert refused.value.code == 2
    assert "argument --party-targets: invalid" in capsys.readouterr().err


@pytest.mark.parametrize("workers", ["1", "2"])
def test_the_fights_are_played_by_the_target_policies_given(capsys, workers):
    fight = ["black_tongues_skirmish", "--count", "Accursed=0", "--runs", "2"]
    flags = ["--monster-targets", "threat", "--party-targets", "random"]
    assert main([*fight, *flags, "--workers", workers]) == 0
    printed = capsys.readouterr().out
    assert "  - the monsters' targets (threat): " in printed
    assert "  - the party's targets (random): " in printed
