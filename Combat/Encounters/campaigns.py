"""Registry of every campaign and its runnable combat scenarios. Select one with
`python RunCombatSimulator.py --scenario <name>`.

Each campaign lives entirely in Combat/Campaigns/<Campaign>/: its party and
encounters are in that folder's encounters.py (Combat/Campaigns/ENCOUNTERS.md),
which its campaign.py loads. To add a campaign, create its folder and add its
CAMPAIGN to the tuple below."""

from collections.abc import Iterable
from pathlib import Path

from Combat.Encounters.campaign import Campaign
from Combat.Campaigns.CurseOfTheLich.campaign import CAMPAIGN as CURSE_OF_THE_LICH
from Combat.Campaigns.GrimsCastle.campaign import CAMPAIGN as GRIMS_CASTLE
from Combat.Campaigns.TimeLoopPR.campaign import CAMPAIGN as TIME_LOOP_PR
from Combat.Encounters.scenario import CombatScenario

CAMPAIGNS: dict[str, Campaign] = {
    campaign.name: campaign
    for campaign in (CURSE_OF_THE_LICH, TIME_LOOP_PR, GRIMS_CASTLE)
}
DEFAULT_CAMPAIGN = CURSE_OF_THE_LICH.name


def _campaigns_by_scenario(campaigns: Iterable[Campaign]) -> dict[str, Campaign]:
    """Each scenario's name, and the campaign it belongs to. Raises
    ValueError for a name two campaigns use."""
    found: dict[str, Campaign] = {}
    for campaign in campaigns:
        for scenario in campaign.scenarios:
            if scenario.name in found:
                raise ValueError(
                    f"Scenario '{scenario.name}' is defined by both "
                    f"'{found[scenario.name].name}' and '{campaign.name}'"
                )
            found[scenario.name] = campaign
    return found


# Scenario name -> the campaign it belongs to, and scenario name -> scenario.
SCENARIO_CAMPAIGNS = _campaigns_by_scenario(CAMPAIGNS.values())
SCENARIOS: dict[str, CombatScenario] = {
    scenario.name: scenario
    for campaign in CAMPAIGNS.values()
    for scenario in campaign.scenarios
}


def campaign_of_player_log(path: str | Path) -> Campaign | None:
    """The campaign whose PlayerLogs/ folder holds the player log at `path`,
    or None for a log kept anywhere else."""
    return next((c for c in CAMPAIGNS.values() if c.owns_player_log(path)), None)


def pick_campaign(
    scenario: str | None = None,
    campaign: str | None = None,
    player_log: str | Path | None = None,
) -> Campaign:
    """The campaign RunCombatSimulator.py runs: --scenario's, else
    --campaign, else the one whose PlayerLogs/ holds --player-log, else
    DEFAULT_CAMPAIGN. Raises ValueError when they disagree: a party log
    played with another campaign's party would be replayed onto the wrong
    characters, and point to encounters that campaign doesn't have."""
    if scenario:
        chosen = SCENARIO_CAMPAIGNS[scenario]
        if campaign and campaign != chosen.name:
            raise ValueError(
                f"--scenario {scenario} belongs to campaign '{chosen.name}', "
                f"not '{campaign}'"
            )
    elif campaign:
        chosen = CAMPAIGNS[campaign]
    else:
        chosen = None
    log_campaign = campaign_of_player_log(player_log) if player_log else None
    if chosen is None:
        chosen = log_campaign or CAMPAIGNS[DEFAULT_CAMPAIGN]
    if log_campaign is not None and log_campaign is not chosen:
        raise ValueError(
            f"--player-log {player_log} is campaign '{log_campaign.name}''s party "
            f"log, not '{chosen.name}''s"
        )
    return chosen
