from core.definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import DwarfFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class DwarfWarcraftSpeciesBuilder(SpeciesBuilder):
    """The World of Warcraft Dwarf. Its traits are word for word the Player's
    Handbook Dwarf's, so it grants the same features."""

    def __init__(self):
        super().__init__(
            name="Dwarf (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = DwarfFeatures.SPEED  # Given by your species
        data.size = DwarfFeatures.SIZE  # Given by your species

        data.add_feature(DwarfFeatures.Darkvision())
        data.add_feature(DwarfFeatures.DwarvenResilience())
        data.add_feature(DwarfFeatures.DwarvenToughness())
        data.add_feature(DwarfFeatures.Stonecunning())
