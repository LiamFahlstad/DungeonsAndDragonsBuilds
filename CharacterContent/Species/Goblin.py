from CharacterContent.Features.SpeciesFeatures import GoblinFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class GoblinSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Goblin",
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = GoblinFeatures.SPEED  # Given by your species
        data.size = GoblinFeatures.SIZE  # Given by your species

        data.add_feature(GoblinFeatures.Darkvision())
        data.add_feature(GoblinFeatures.FeyAncestry())
        data.add_feature(GoblinFeatures.FuryOfTheSmall())
        data.add_feature(GoblinFeatures.NimbleEscape())
