"""Curse of the Lich's party, from its encounters.py, for scripts that
build the characters themselves (RunBuildGroups.py)."""

from Builds.Characters.Y2024_Artificer_Cartographer_ObmarStalskagg import (
    Y2024ArtificerCartographerObmarStalskaggCharacterBuilder,
)
from combat.campaigns.curse_of_the_lich.encounters import CONFIG
from model.character import Character


def get_players_group_not_obmar() -> list[Character]:
    """The party without Obmar, built, in party order."""
    return [
        builder().build()
        for builder in CONFIG.party.members
        if builder is not Y2024ArtificerCartographerObmarStalskaggCharacterBuilder
    ]
