from Core.Definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import PandarenFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class PandarenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Pandaren",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = PandarenFeatures.SPEED  # Given by your species
        data.size = PandarenFeatures.SIZE  # Given by your species

        data.add_feature(PandarenFeatures.Bouncy())
        data.add_feature(PandarenFeatures.Darkvision())
        data.add_feature(PandarenFeatures.InnerPeace())
        data.add_feature(PandarenFeatures.QuakingPalm())
