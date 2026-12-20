from rules.sourcebooks import Sourcebook
from character_content.features.species_features import dwarf_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class DwarfWarcraftSpeciesBuilder(SpeciesBuilder):
    """The World of Warcraft Dwarf. Its traits are word for word the Player's
    Handbook Dwarf's, so it grants the same features."""

    def __init__(self):
        super().__init__(
            name="Dwarf (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = dwarf_features.SPEED  # Given by your species
        data.size = dwarf_features.SIZE  # Given by your species

        data.add_feature(dwarf_features.Darkvision())
        data.add_feature(dwarf_features.DwarvenResilience())
        data.add_feature(dwarf_features.DwarvenToughness())
        data.add_feature(dwarf_features.Stonecunning())
