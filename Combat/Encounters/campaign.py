from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import Combat.Encounters.config as EncounterConfig
from Combat.Encounters.scenario import CombatScenario
from Core.Wording import title_from_id
from Model.Character import Character


@dataclass
class Campaign:
    """A self-contained campaign living in Combat/Campaigns/<Campaign>/: its
    tracked party, its scenarios, and the folders holding its logs.

    `name` is the key used on the command line (--campaign). `players` builds
    the party's members, tracked by --player-log, and `party_allies` the
    allies who travel with them (Combat/Encounters/party_allies.py). Player logs live in
    `<folder>/PlayerLogs/` (the party's is `<party_id>.json`), encounter logs
    in `<folder>/CombatLogs/`. Campaigns are made from their encounters.py
    config (from_config)."""

    name: str
    folder: Path
    players: Callable[[], list[Character]]
    # The encounters.py config it was made from (from_config).
    config: EncounterConfig.CampaignSpec
    scenarios: list[CombatScenario] = field(default_factory=list)

    @property
    def title(self) -> str:
        """How the statistics report names it, e.g. "Curse of the Lich"."""
        return self.config.title

    @property
    def party_allies(self) -> list[EncounterConfig.CombatantSpec]:
        """The allies who travel with the party (PartySpec.allies)."""
        return self.config.party.allies

    @property
    def party_id(self) -> str:
        """The party's id, which names its player log."""
        return self.config.party.id

    def member_names(self) -> list[str]:
        """The character names of the party's members (`players`), building
        the party; character_names reads a party already built."""
        return character_names(self.players())

    @property
    def display_title(self) -> str:
        return self.title or title_from_id(self.name)

    @property
    def player_log_dir(self) -> Path:
        return self.folder / "PlayerLogs"

    @property
    def combat_log_dir(self) -> Path:
        return self.folder / "CombatLogs"

    @property
    def default_player_log(self) -> Path:
        """The party's player log, PlayerLogs/<party id>.json."""
        return self.player_log_dir / f"{self.party_id}.json"

    def owns_player_log(self, path: str | Path) -> bool:
        """Whether `path` is a player log in this campaign's PlayerLogs/."""
        return Path(path).resolve().parent == self.player_log_dir.resolve()

    @classmethod
    def from_config(
        cls, spec: EncounterConfig.CampaignSpec, folder: str | Path
    ) -> "Campaign":
        """The campaign `spec` (its encounters.py CONFIG, see
        Combat/Campaigns/ENCOUNTERS.md) describes, with its logs in `folder`."""
        return cls(
            name=spec.name,
            folder=Path(folder),
            players=lambda: EncounterConfig.build_party(spec),
            config=spec,
            scenarios=[
                CombatScenario.from_spec(e, spec.party) for e in spec.encounters
            ],
        )


def character_names(party: list[Character]) -> list[str]:
    """The character names of a built party. Raises ValueError for a member
    without one, which a finished character always has."""
    names = []
    for character in party:
        if character.character_name is None:
            raise ValueError("a party member has no character name")
        names.append(character.character_name)
    return names
