"""Curse of the Lich's party, from its encounters.py, for scripts that
build the characters themselves (run_build_groups.py)."""

from builds.characters.y2024_artificer_cartographer_obmar_stalskagg import (
    Y2024ArtificerCartographerObmarStalskaggCharacterBuilder,
)
from builds.characters.y2024_monk_elements_kivi_jatti import (
    Y2024MonkElementsKiviJattiCharacterBuilder,
)
from builds.characters.y2024_sorcerer_wild_magic_plos_smorficka import (
    Y2024SorcererWildMagicPlosSmorfickaCharacterBuilder,
)
from campaigns.curse_of_the_lich.encounters import CONFIG
from engine.character.character import Character


def get_players_group_not_obmar() -> list[Character]:
    """The original party without Obmar, built, in party order."""
    return [
        builder().build()
        for builder in CONFIG.party.members
        if builder
        not in (
            Y2024ArtificerCartographerObmarStalskaggCharacterBuilder,
            Y2024SorcererWildMagicPlosSmorfickaCharacterBuilder,
        )
    ]


def get_players_group_post_kivi_death() -> list[Character]:
    """The party after Kivi's death, with Plös, built, in party order."""
    return [
        builder().build()
        for builder in CONFIG.party.members
        if builder is not Y2024MonkElementsKiviJattiCharacterBuilder
    ]
