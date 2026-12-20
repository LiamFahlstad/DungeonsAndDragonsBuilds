from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from character_content.features.species_features import dwarf_features
from character_content.species.species_builder import SpeciesBuilder


class DwarfSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Dwarf",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = dwarf_features.SPEED  # Given by your species
        data.size = dwarf_features.SIZE  # Given by your species

        data.add_feature(dwarf_features.Darkvision())
        data.add_feature(dwarf_features.DwarvenResilience())
        data.add_feature(dwarf_features.DwarvenToughness())
        data.add_feature(dwarf_features.Stonecunning())
