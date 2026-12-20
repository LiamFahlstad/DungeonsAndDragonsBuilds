"""Curse of the Lich's party, from its encounters.py, for scripts that
build the characters themselves (run_build_groups.py)."""

from builds.characters.y2024_artificer_cartographer_obmar_stalskagg import (
    Y2024ArtificerCartographerObmarStalskaggCharacterBuilder,
)
from combat.campaigns.curse_of_the_lich.encounters import CONFIG
from engine.character.character import Character


def get_players_group_not_obmar() -> list[Character]:
    """The party without Obmar, built, in party order."""
    return [
        builder().build()
        for builder in CONFIG.party.members
        if builder is not Y2024ArtificerCartographerObmarStalskaggCharacterBuilder
    ]
