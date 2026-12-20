from core.definitions import Sourcebook
from Model.Grants import Grants
from CharacterContent.Features.SpeciesFeatures import DwarfFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder


class DwarfSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Dwarf",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = DwarfFeatures.SPEED  # Given by your species
        data.size = DwarfFeatures.SIZE  # Given by your species

        data.add_feature(DwarfFeatures.Darkvision())
        data.add_feature(DwarfFeatures.DwarvenResilience())
        data.add_feature(DwarfFeatures.DwarvenToughness())
        data.add_feature(DwarfFeatures.Stonecunning())
