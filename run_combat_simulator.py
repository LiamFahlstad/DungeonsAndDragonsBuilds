import argparse
import logging
import sys

import combat.encounters.campaigns as Scenarios
from combat.combat_ui_qt import CombatAppQt
from combat.encounters.campaign import Campaign, character_names
from combat.encounters.scenario import CombatScenario
from combat.fight.encounter_log import scenario_log_path
from combat.logs.files import BrokenLogError


def show_combat_log_in_terminal() -> None:
    """What the window says in the terminal (a log set up or restarted, a
    line not logged, an Undo): its message alone on stdout, at every level."""
    terminal = logging.StreamHandler(sys.stdout)
    terminal.setFormatter(logging.Formatter("%(message)s"))
    combat_log = logging.getLogger("Combat")
    combat_log.addHandler(terminal)
    combat_log.setLevel(logging.DEBUG)
    combat_log.propagate = False


def make_parser() -> argparse.ArgumentParser:
    """The command line's options."""
    parser = argparse.ArgumentParser(description="DnD Combat Engine")
    parser.add_argument(
        "--scenario",
        choices=sorted(Scenarios.SCENARIOS.keys()),
        default=None,
        help="Encounter to play, an id from its campaign's encounters.py. Its log, "
        "CombatLogs/<id>.json, is set up from the config when the encounter is "
        "opened. When it holds a fight in progress, the window "
        "asks whether to continue it or restart it (the old log is kept as a backup). Omit "
        "it with --player-log to open the party between encounters.",
    )
    parser.add_argument(
        "--campaign",
        choices=sorted(Scenarios.CAMPAIGNS.keys()),
        default=None,
        help="Campaign to run: its encounters.py gives the party --player-log tracks "
        "and the encounters Load Encounter offers. Defaults to --scenario's campaign, "
        "else the campaign whose PlayerLogs/ folder holds --player-log, else "
        f"'{Scenarios.DEFAULT_CAMPAIGN}'.",
    )
    parser.add_argument(
        "--player-log",
        nargs="?",
        const="",
        default=None,
        help="Path to a persistent player log JSON file "
        "(e.g. combat/campaigns/curse_of_the_lich/PlayerLogs/main_party.json), or "
        "--player-log alone for the campaign's own party log "
        "(PlayerLogs/<party id>.json). A log in a campaign's PlayerLogs/ folder "
        "picks that campaign. "
        "It is the party's journal: one line per encounter, rest or stretch between "
        "encounters, each encounter and stretch pointing to its log with the details "
        "(what happens between encounters is logged to "
        "CombatLogs/BetweenEncounters/). The campaign's party is loaded and brought to its "
        "current HP/conditions/slots by replaying those logs since the last long rest. "
        "Who of the party takes part in an encounter is in encounters.py.",
    )
    parser.add_argument(
        "--rest",
        choices=["long", "short"],
        default=None,
        help="Apply a rest to the tracked party instead of launching a session (requires "
        "--player-log). 'long' records a long rest in the player log, after which the party "
        "is fully rested (HP, spell slots, feature uses), without opening any window. "
        "'short' opens a small healing window (not the main combat window) where each "
        "player can be healed a manually-entered amount.",
    )
    parser.add_argument(
        "--difficulty",
        action="store_true",
        help="Print the D&D 2024 difficulty analysis for --scenario's encounter against the "
        "levels of the players taking part (from encounters.py), then exit without "
        "opening the application window.",
    )
    return parser


def pick_campaign(
    parser: argparse.ArgumentParser, args: argparse.Namespace
) -> Campaign:
    """The campaign the options name, with a bare --player-log made that
    campaign's own party log in `args`."""
    try:
        campaign = Scenarios.pick_campaign(
            args.scenario, args.campaign, args.player_log or None
        )
    except ValueError as error:
        parser.error(str(error))
    if args.player_log == "":
        args.player_log = str(campaign.default_player_log)
    elif args.player_log and not campaign.owns_player_log(args.player_log):
        print(
            f"Note: {args.player_log} isn't in any campaign's PlayerLogs/ folder; "
            f"it's tracked with {campaign.name}'s party.",
            file=sys.stderr,
        )
    if args.player_log:
        print(f"Campaign: {campaign.display_title}, party log {args.player_log}")
    return campaign


def run_rest(rest: str, player_log: str, campaign: Campaign) -> None:
    """A long rest recorded in the party log, or the short-rest healing window."""
    from combat.combat_ui_qt.rest import apply_long_rest, run_short_rest

    if rest == "long":
        apply_long_rest(player_log)
        print(
            f"Long rest recorded in {player_log}: the party is fully rested "
            "from the next run on."
        )
    else:
        run_short_rest(player_log, campaign)


def print_difficulty(
    parser: argparse.ArgumentParser,
    scenario: CombatScenario | None,
    campaign: Campaign,
) -> None:
    """The D&D 2024 difficulty of `scenario`'s monsters, less its allies,
    against the levels of the party members taking part."""
    if scenario is None or not (combatants := scenario.build_combatants()):
        parser.error("--difficulty requires --scenario to have monsters to evaluate")
    allies = scenario.build_allies()
    party = campaign.players()
    taking_part = scenario.members_taking_part(character_names(party))
    character_sheets = [cs for cs in party if cs.character_name in taking_part]
    if not character_sheets:
        parser.error(
            f"--difficulty requires character levels, and {campaign.name}'s "
            "encounters.py has no party taking part in this encounter"
        )

    from combat.encounters.difficulty import (
        BOSS_FIGHT_BUDGET_SCALE,
        evaluate_encounter_combatants,
    )

    character_levels = [cs.character_level for cs in character_sheets]
    result = evaluate_encounter_combatants(character_levels, combatants, allies)

    print(f"Scenario: {scenario.name}")
    print(f"Party levels: {character_levels}")
    print(f"Monsters: {[c.combatant_type for c in combatants]}")
    if allies:
        print(f"Allies: {[c.combatant_type for c in allies]}")
    print(f"Base XP: {result.xp}")
    print(f"Adjusted XP: {result.xp}")
    print(
        "Party thresholds -- "
        f"Low: {result.thresholds.low}, "
        f"Moderate: {result.thresholds.moderate}, "
        f"High: {result.thresholds.high}"
    )
    if allies:
        print(f"Difficulty (monsters only): {result.monsters_difficulty}")
        print(f"Ally XP: -{result.ally_xp}")
        print(f"Net XP (monsters - allies): {result.net_xp}")
    print(f"Difficulty: {result.difficulty}")
    print(f"Net XP / High threshold: {result.high_budget_ratio:.2f}x")
    if scenario.boss:
        print(
            f"Boss fight thresholds (x{BOSS_FIGHT_BUDGET_SCALE}, a party with "
            "all its resources) -- "
            f"Low: {result.boss_thresholds.low}, "
            f"Moderate: {result.boss_thresholds.moderate}, "
            f"High: {result.boss_thresholds.high}"
        )
        print(f"Difficulty as a boss fight: {result.boss_difficulty}")
    print(f"XP awarded: {result.xp}")


def launch(
    scenario: CombatScenario | None, campaign: Campaign, player_log: str | None
) -> None:
    """Open the combat window on `scenario` (None: the party between
    encounters), with the party tracked by `player_log` if one is given."""
    log_path = None
    if scenario is not None:
        log_path = scenario_log_path(campaign.combat_log_dir, scenario.name)

    party = campaign.players()
    try:
        app = CombatAppQt(
            combatants=[],
            character_sheets=party if player_log else [],
            combat_log_dir=campaign.combat_log_dir,
            combatants_per_column=scenario.combatants_per_column if scenario else 4,
            log_path=log_path,
            player_log_path=player_log,
            scenario_name=scenario.name if scenario else None,
            scenarios=campaign.scenarios,
            party_names=character_names(party),
            party_allies=campaign.party_allies,
        )
        app.run()
    except BrokenLogError as error:
        # The party is replayed from its logs: say which one is broken and
        # how to get it back, instead of a traceback.
        sys.exit(str(error))


def main() -> None:
    show_combat_log_in_terminal()
    parser = make_parser()
    args = parser.parse_args()

    if args.rest and args.player_log is None:
        parser.error("--rest requires --player-log")
    if args.difficulty and args.rest:
        parser.error("--difficulty cannot be combined with --rest")

    campaign = pick_campaign(parser, args)

    if args.rest:
        run_rest(args.rest, args.player_log, campaign)
        sys.exit(0)

    if args.scenario is None and not args.player_log:
        args.scenario = campaign.scenarios[0].name
    scenario = Scenarios.SCENARIOS[args.scenario] if args.scenario else None

    if args.difficulty:
        print_difficulty(parser, scenario, campaign)
        sys.exit(0)

    launch(scenario, campaign, args.player_log)


if __name__ == "__main__":
    main()
