from rules.sourcebooks import Sourcebook
from content.species import dwarf
from content.species.species_builder import SpeciesBuilder, SpeciesGrants


class DwarfWarcraftSpeciesBuilder(SpeciesBuilder):
    """The World of Warcraft Dwarf. Its traits are word for word the Player's
    Handbook Dwarf's, so it grants the same features."""

    def __init__(self):
        super().__init__(
            name="Dwarf (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = dwarf.SPEED  # Given by your species
        data.size = dwarf.SIZE  # Given by your species

        data.add_feature(dwarf.Darkvision())
        data.add_feature(dwarf.DwarvenResilience())
        data.add_feature(dwarf.DwarvenToughness())
        data.add_feature(dwarf.Stonecunning())
