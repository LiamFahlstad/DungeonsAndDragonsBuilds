"""Grim's Castle: the party and every encounter it can run (format:
Combat/Campaigns/ENCOUNTERS.md). Each encounter's log is an empty {} until the
encounter is opened, which sets it up from here. After changing this, check it:
python -m Combat.Tools.prepare_encounters --campaign grims_castle"""

from Combat.Encounters.basic_stat_blocks import Bull, Player1
from Combat.Encounters.config import (
    CampaignSpec,
    CombatantSpec,
    EncounterSpec,
    PartySpec,
)

CONFIG = CampaignSpec(
    name="grims_castle",
    title="Grim's Castle",
    description="No character sheets yet, so there is no tracked party: four placeholder players join each encounter as allies. Every encounter below is logged in CombatLogs/<id>.json, empty until it's opened, then set up from its encounter below.",
    party=PartySpec(id="main_party", members=[]),
    encounters=[
        EncounterSpec(
            id="grims_castle_bull",
            title="The Bull",
            description="A bull, against the four placeholder players.",
            monsters=[
                CombatantSpec(Bull),
            ],
            allies=[
                CombatantSpec(Player1, "Player", count=4),
            ],
        ),
    ],
)
