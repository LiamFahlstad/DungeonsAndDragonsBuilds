from core.definitions import Sourcebook
from CharacterContent.Features.SpeciesFeatures import WorgenFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class WorgenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Worgen",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = WorgenFeatures.SPEED  # Given by your species
        data.size = WorgenFeatures.SIZE  # Given by your species

        data.add_feature(WorgenFeatures.Darkflight())
        # It spends a use of Darkflight ("use that trait to shape-shift").
        data.add_feature(
            WorgenFeatures.InstinctualShift(), extends=WorgenFeatures.Darkflight
        )
