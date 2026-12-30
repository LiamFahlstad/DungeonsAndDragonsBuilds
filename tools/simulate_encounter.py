"""Play one of a campaign's encounters many times through the fight core
(combat/simulation/) and print what happened: who won, how many rounds the
fights took, who died or dropped to 0 Hit Points, and what the simulation
didn't do. Use it to balance an encounter before the table plays it.

Run from the repo root:
    python -m tools.simulate_encounter wrath_of_durmor
    python -m tools.simulate_encounter wrath_of_durmor --runs 500 --seed 7
    python -m tools.simulate_encounter cursed_harald --leave-out Kivi
    python -m tools.simulate_encounter goblin_scouting_party --count "Goblin Boss=1"
    python -m tools.simulate_encounter cursed_harald --monster-targets threat

The party is the encounter's campaign's party, those of it the encounter's
`players` names. --leave-out (repeatable) leaves a party member or ally out,
by part of a name. --count LINE=N (repeatable) sets how many there are of a
monster line, by its name in encounters.py; 0 leaves the line out.
--monster-targets and --party-targets say how each side picks whom it
attacks: weakest, random, threat or hold, which the report explains.
The monsters attack a dying enemy first, unless
--no-finish-dying is given. The same
seed plays the same fights, however many --workers (processes, one per
CPU by default) share them. A fight takes a few seconds, so 100 runs of a
big encounter take a minute or more: progress is printed as it goes.
"""

import argparse
import os
import sys
import time
from functools import partial

import campaigns as Scenarios
from combat.encounters.config import UnknownPlayer
from combat.simulation.runner import (
    ROUND_LIMIT,
    Report,
    run_batch,
    run_batch_in_parallel,
)
from combat.simulation.setup import FightSetup, Lineup, set_up
from combat.simulation.tally import Stat
from combat.simulation.targets import (
    DEFAULT_TARGETS,
    TargetPolicies,
    TargetPolicy,
)

DEFAULT_RUNS = 100
# A fixed seed, so a bare run gives the same report every time.
DEFAULT_SEED = 1
# A progress line is printed after every this many fights.
PROGRESS_EVERY = 10
# The most worker processes a batch is shared among: ProcessPoolExecutor's
# limit on Windows.
MAX_WORKERS = 61
# The fights are shared out among this many processes unless --workers says
# otherwise: one per CPU, up to MAX_WORKERS.
DEFAULT_WORKERS = min(os.cpu_count() or 1, MAX_WORKERS)


def positive_int(text: str) -> int:
    """An argparse type: a whole number of at least 1."""
    try:
        number = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} isn't a whole number")
    if number < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1, not {number}")
    return number


def line_count(text: str) -> tuple[str, int]:
    """An argparse type: a --count, "LINE=N", as the monster line's name and
    its count. The name may hold spaces ("Goblin Boss=1"); the count is a
    whole number of 0 or more (a count below 0 is set_up's to refuse)."""
    name, equals, number = text.rpartition("=")
    name = name.strip()
    if not equals or not name:
        raise argparse.ArgumentTypeError(f"{text!r} isn't LINE=N")
    try:
        return name, int(number)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r}: {number!r} isn't a whole number")


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("encounter", help="the encounter's id, from encounters.py")
    parser.add_argument(
        "--leave-out",
        action="append",
        default=[],
        metavar="NAME",
        help="a party member or ally who stays out, by part of a name (repeatable)",
    )
    parser.add_argument(
        "--count",
        action="append",
        default=[],
        type=line_count,
        metavar="LINE=N",
        help="how many there are of a monster line; 0 leaves it out (repeatable)",
    )
    parser.add_argument("--runs", type=positive_int, default=DEFAULT_RUNS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument(
        "--round-limit",
        type=positive_int,
        default=ROUND_LIMIT,
        help="a fight still going after this many rounds stops, timed out",
    )
    parser.add_argument(
        "--workers",
        type=positive_int,
        default=DEFAULT_WORKERS,
        help="how many processes share the fights (default: one per CPU)",
    )
    for flag, side, default in (
        ("--monster-targets", "monsters", DEFAULT_TARGETS.monsters),
        ("--party-targets", "party", DEFAULT_TARGETS.party),
    ):
        parser.add_argument(
            flag,
            type=TargetPolicy,
            choices=list(TargetPolicy),
            default=default,
            help=f"how each of the {side} picks whom to attack (default: {default})",
        )
    parser.add_argument(
        "--finish-dying",
        action=argparse.BooleanOptionalAction,
        default=DEFAULT_TARGETS.finish_dying,
        help="whether the monsters attack a dying enemy before one" " that is up",
    )
    return parser


def lineup_from(parser: argparse.ArgumentParser, args: argparse.Namespace) -> Lineup:
    """The Lineup --leave-out and --count give. A line counted twice is a
    usage error: which of the two was meant isn't for the command to guess."""
    counts: dict[str, int] = {}
    for name, count in args.count:
        if name in counts:
            parser.error(f"--count: {name!r} is counted twice")
        counts[name] = count
    return Lineup(left_out=tuple(args.leave_out), counts=counts)


def percent(count: int, runs: int) -> str:
    """`count` of `runs` as a percentage, "12.5%"."""
    return f"{count / runs:.1%}"


def sorted_by_count(counts: dict[str, int]) -> list[tuple[str, int]]:
    """`counts` highest first, a tie in name order."""
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def counter_lines(title: str, counts: dict[str, int]) -> list[str]:
    """A titled list of `counts`, one line per name, highest first."""
    lines = [f"  {title}:"]
    if not counts:
        lines.append("    none")
    for name, count in sorted_by_count(counts):
        lines.append(f"    {count:>6}  {name}")
    return lines


# The statistics table's columns after DPR: a Stat, averaged over the fights.
STAT_COLUMNS = {
    "Dealt": Stat.DAMAGE_DEALT,
    "Taken": Stat.DAMAGE_TAKEN,
    "Healed": Stat.HEALING_DONE,
    "Regained": Stat.HEALING_RECEIVED,
    "Temp HP": Stat.TEMP_HP_GIVEN,
    "Attacks": Stat.ATTACKS,
    "Hits": Stat.HITS,
    "Slots": Stat.SPELL_SLOTS,
    "KOs": Stat.KNOCKOUTS,
    "Drops": Stat.DROPS,
    "Helped up": Stat.HELPED_UP,
}


def statistics_lines(report: Report) -> list[str]:
    """The table of what each combatant did: its damage per round (DPR), then
    each of STAT_COLUMNS on average a fight."""
    width = max((len(name) for name in report.stats), default=0)
    heads = ["DPR", *STAT_COLUMNS]
    lines = [
        "Statistics (DPR: damage dealt for each round of the fight; the rest:"
        " average a fight):",
        f"  {'':<{width}}" + "".join(f"  {head:>9}" for head in heads),
    ]
    for name, stats in report.stats.items():
        values = [report.damage_per_round(name)]
        for stat in STAT_COLUMNS.values():
            values.append(stats[stat] / report.runs)
        lines.append(
            f"  {name:<{width}}" + "".join(f"  {value:>9.1f}" for value in values)
        )
    lines += [
        "  Dealt and Taken: after Resistance, with what Temporary Hit Points soak"
        " up and what goes past 0 Hit Points. Healed: Hit Points it gave back, to"
        " itself too. Attacks: attack rolls, not saving throws. Slots: Pact Magic"
        " slots too.",
        "  KOs: creatures it dropped to 0 Hit Points. Helped up: others it"
        " brought back up from 0. A summoned creature isn't listed.",
    ]
    return lines


def report_lines(report: Report, *, encounter: str, seed: int) -> list[str]:
    """The lines the command prints for `report`, a batch of `encounter`'s
    fights played with `seed`: the header, the outcomes, the rounds, each
    player character and then each other combatant, what each of them did
    (statistics_lines), the triggers accepted,
    and what wasn't simulated."""
    runs = report.runs
    lines = [f"Encounter: {encounter}, {runs} runs, seed {seed}"]
    lines.append(f"Tactic: {report.tactic}")
    lines.append("Policies:")
    for policy in report.policies:
        lines.append(f"  - {policy}")

    lines.append("")
    lines.append("Outcomes:")
    outcomes = [
        ("the party won", report.party_wins),
        ("the monsters won", report.monster_wins),
        ("timed out", report.timed_out),
        ("every player character died", report.wipe_outs),
    ]
    for label, count in outcomes:
        lines.append(f"  {label:<28} {count:>6}  {percent(count, runs):>6}")
    lines.append(
        f"Rounds: mean {report.mean_rounds:.1f},"
        f" standard deviation {report.rounds_spread:.1f}"
    )

    names = [*report.deaths, *report.drops_to_0]
    width = max(len(name) for name in names) if names else 0
    lines.append("")
    lines.append("Player characters (fights died in, times dropped to 0 Hit Points):")
    for name, died in report.deaths.items():
        drops = report.drops_to_0[name]
        lines.append(
            f"  {name:<{width}}  died {died:>6}  {percent(died, runs):>6}"
            f"   dropped to 0 {drops:>6}"
        )
    lines.append("Other combatants (times dropped to 0 Hit Points):")
    others = [name for name in report.drops_to_0 if name not in report.deaths]
    if not others:
        lines.append("  none")
    for name in others:
        lines.append(f"  {name:<{width}}  {report.drops_to_0[name]:>6}")

    lines.append("")
    lines += statistics_lines(report)
    lines.append("")
    lines.append("Used:")
    lines += counter_lines("Bonus Actions", report.bonus_actions_used)
    lines += counter_lines("Triggers accepted", report.triggers_accepted)
    lines.append("")
    not_simulated = report.not_simulated
    lines.append("Not simulated:")
    lines += counter_lines("Triggers declined", not_simulated.declined)
    lines += counter_lines("Not used, out of what it spends", not_simulated.refused)
    lines += counter_lines("Damage the tactic couldn't judge", not_simulated.skipped)
    lines += counter_lines("Prompts left for the GM", not_simulated.prompts)
    lines.append("Nothing the tactic can use:")
    if not not_simulated.nothing_to_use:
        lines.append("  none")
    for name in not_simulated.nothing_to_use:
        lines.append(f"  {name}")
    lines.append("One attack a turn, its Multiattack not in its fields:")
    if not not_simulated.one_attack:
        lines.append("  none")
    for name in not_simulated.one_attack:
        lines.append(f"  {name}")
    return lines


def setup_for(encounter_id: str, lineup: Lineup) -> FightSetup:
    """The FightSetup of the encounter `encounter_id` (one SCENARIO_CAMPAIGNS
    has), its campaign's party lined up by `lineup`: what main fights, and
    what each worker process makes for itself. set_up's UnknownPlayer or
    ValueError for a lineup that doesn't fit."""
    campaign = Scenarios.SCENARIO_CAMPAIGNS[encounter_id]
    config = campaign.config
    [encounter] = [e for e in config.encounters if e.id == encounter_id]
    return set_up(encounter, config.party, campaign.players(), lineup)


def main(argv: list[str] | None = None) -> int:
    parser = make_parser()
    args = parser.parse_args(argv)
    lineup = lineup_from(parser, args)
    campaign = Scenarios.SCENARIO_CAMPAIGNS.get(args.encounter)
    if campaign is None:
        parser.error(
            f"no encounter {args.encounter!r}; the encounters are:"
            f" {', '.join(sorted(Scenarios.SCENARIO_CAMPAIGNS))}"
        )
    try:
        setup = setup_for(args.encounter, lineup)
    except (UnknownPlayer, ValueError) as error:
        # args[0], not str(error): str() of a KeyError (UnknownPlayer) quotes it.
        parser.error(error.args[0])

    targets = TargetPolicies(
        monsters=args.monster_targets,
        party=args.party_targets,
        finish_dying=args.finish_dying,
    )
    started = time.monotonic()

    def show_progress(played: int) -> None:
        if played % PROGRESS_EVERY == 0 or played == args.runs:
            seconds = time.monotonic() - started
            print(f"  {played}/{args.runs} fights, {seconds:.0f} s", file=sys.stderr)

    workers = min(args.workers, args.runs, MAX_WORKERS)
    if workers == 1:
        report = run_batch(
            setup,
            runs=args.runs,
            seed=args.seed,
            round_limit=args.round_limit,
            targets=targets,
            on_run=show_progress,
        )
    else:
        report = run_batch_in_parallel(
            partial(setup_for, args.encounter, lineup),
            workers=workers,
            runs=args.runs,
            seed=args.seed,
            round_limit=args.round_limit,
            targets=targets,
            on_run=show_progress,
        )
    print("\n".join(report_lines(report, encounter=args.encounter, seed=args.seed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
