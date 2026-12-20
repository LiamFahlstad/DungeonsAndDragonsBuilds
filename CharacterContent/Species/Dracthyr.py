from core.definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import DracthyrFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class DracthyrSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Dracthyr",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = DracthyrFeatures.SPEED  # Given by your species
        data.size = DracthyrFeatures.SIZE  # Given by your species

        data.add_feature(DracthyrFeatures.Darkvision())
        data.add_feature(DracthyrFeatures.GlidingWings())
        data.add_feature(DracthyrFeatures.NaturalWeaponry())
        data.add_feature(DracthyrFeatures.Visage())
        if data.character_level >= DracthyrFeatures.DRACONIC_FLIGHT_LEVEL:
            data.add_feature(DracthyrFeatures.DraconicFlight())
