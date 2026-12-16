from Core.Definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import VulperaFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class VulperaSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Vulpera",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = VulperaFeatures.SPEED  # Given by your species
        data.size = VulperaFeatures.SIZE  # Given by your species

        data.add_feature(VulperaFeatures.Darkvision())
        data.add_feature(VulperaFeatures.FireResistance())
        data.add_feature(VulperaFeatures.NoseForTrouble())
        data.add_feature(VulperaFeatures.VulperaNimbleness())
