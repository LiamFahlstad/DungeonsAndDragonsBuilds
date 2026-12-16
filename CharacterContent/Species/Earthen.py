from Core.Definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import EarthenFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class EarthenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Earthen",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = EarthenFeatures.SPEED  # Given by your species
        data.size = EarthenFeatures.SIZE  # Given by your species

        data.add_feature(EarthenFeatures.AzeriteSurge())
        data.add_feature(EarthenFeatures.Darkvision())
        data.add_feature(EarthenFeatures.EarthenResilience())
        data.add_feature(EarthenFeatures.IngestMinerals())
        data.add_feature(EarthenFeatures.QuietContemplation())
