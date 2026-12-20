"""Check a campaign's encounters.py and get each encounter's log,
CombatLogs/<encounter id>.json, ready: an empty {} until the encounter is
opened, when the combat window sets it up from its EncounterSpec
(combat/fight/encounter_log.py). Run it after changing encounters.py: a log whose
fight hasn't started is emptied, so the changed config sets it up.

Run from the repo root:
    python -m combat.tools.prepare_encounters                         # the default campaign
    python -m combat.tools.prepare_encounters --campaign time_loop_pr
    python -m combat.tools.prepare_encounters --all                   # every campaign
    python -m combat.tools.prepare_encounters --check                 # check only, write nothing
    python -m combat.tools.prepare_encounters wrath_of_durmor         # only these encounters

Nothing is written while the config has problems (unknown monsters or
builds, players not in the party, bad or repeated ids). A missing log is
created empty; one set up but not started is emptied; a fight in progress
or ended is left as it is, and so is a log that can't be read (it says how to
get it back). Logs in CombatLogs/ named after no encounter (an id that was
renamed or removed) are listed, since the window never opens them.
combat/campaigns/ENCOUNTERS.md documents the config.
"""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import combat.encounters.campaigns as Scenarios
from combat.encounters.campaign import Campaign
from combat.encounters.config import validate
from combat.fight.encounter_log import LogPreparation, empty_log, scenario_log_path
from combat.logs.files import BrokenLogError

# What the tool says of a log that can't be read.
BROKEN = "can't be read, left as it is"
# What a check (writing nothing) says it would do instead.
_WOULD_BE = {LogPreparation.CREATED_EMPTY, LogPreparation.EMPTIED}


@dataclass(frozen=True)
class Prepared:
    """What happened to one encounter's log: what empty_log did, or the
    error that kept a broken log from being read (it is left as it is)."""

    encounter: str
    outcome: LogPreparation | BrokenLogError

    @property
    def broken(self) -> bool:
        return isinstance(self.outcome, BrokenLogError)

    def text(self, write: bool) -> str:
        """What the tool prints for it; with write False (a check), what
        writing would do: "would be emptied"."""
        if isinstance(self.outcome, BrokenLogError):
            return f"{BROKEN}\n{self.outcome}"
        if not write and self.outcome in _WOULD_BE:
            return f"would be {self.outcome}"
        return self.outcome


def prepare_campaign(
    campaign: Campaign, only: list[str] | None = None, write: bool = True
) -> tuple[list[str], list[Prepared]]:
    """(problems, what happened to each encounter's log). Nothing is
    written when there are problems."""
    party_names = campaign.member_names()
    problems = validate(campaign.config, party_names)
    known = {s.name for s in campaign.scenarios}
    problems += [
        f"no encounter called {name!r}" for name in only or [] if name not in known
    ]
    if problems:
        return problems, []
    results = []
    for scenario in campaign.scenarios:
        if only and scenario.name not in only:
            continue
        path = scenario_log_path(campaign.combat_log_dir, scenario.name)
        try:
            results.append(Prepared(scenario.name, empty_log(path, write)))
        except BrokenLogError as error:
            results.append(Prepared(scenario.name, error))
    return problems, results


def logs_without_encounter(campaign: Campaign) -> list[Path]:
    """The logs in the campaign's CombatLogs/ named after no encounter in
    its encounters.py (not counting restart backups): the window never opens
    them, and their fight is lost to the party's state."""
    folder = Path(campaign.combat_log_dir)
    if not folder.is_dir():
        return []
    known = {s.name for s in campaign.scenarios}
    return sorted(
        path
        for path in folder.glob("*.json")
        if path.stem not in known and "_restarted_" not in path.stem
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("encounters", nargs="*", help="only these encounter ids")
    parser.add_argument(
        "--campaign",
        choices=sorted(Scenarios.CAMPAIGNS),
        default=Scenarios.DEFAULT_CAMPAIGN,
    )
    parser.add_argument("--all", action="store_true", help="every campaign")
    parser.add_argument(
        "--check", action="store_true", help="check the config; write nothing"
    )
    args = parser.parse_args(argv)

    campaigns = (
        list(Scenarios.CAMPAIGNS.values())
        if args.all
        else [Scenarios.CAMPAIGNS[args.campaign]]
    )
    failed = False
    for campaign in campaigns:
        print(f"{campaign.display_title} ({campaign.folder / 'encounters.py'})")
        problems, results = prepare_campaign(
            campaign, args.encounters or None, write=not args.check
        )
        for problem in problems:
            print(f"  PROBLEM: {problem}")
        failed |= bool(problems)
        for prepared in results:
            failed |= prepared.broken
            print(f"  {prepared.encounter:<40} {prepared.text(not args.check)}")
        for path in logs_without_encounter(campaign):
            print(
                f"  NO ENCOUNTER: {path.name} matches no encounter id in "
                "encounters.py; rename it to the encounter's id, or delete it"
            )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
