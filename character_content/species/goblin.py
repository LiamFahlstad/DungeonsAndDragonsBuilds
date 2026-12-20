from rules.sourcebooks import Sourcebook
from character_content.features.species_features import goblin_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class GoblinSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Goblin",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = goblin_features.SPEED  # Given by your species
        data.size = goblin_features.SIZE  # Given by your species

        data.add_feature(goblin_features.Darkvision())
        data.add_feature(goblin_features.FeyAncestry())
        data.add_feature(goblin_features.FuryOfTheSmall())
        data.add_feature(goblin_features.NimbleEscape())
