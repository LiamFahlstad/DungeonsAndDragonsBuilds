from rules.sourcebooks import Sourcebook
from character_content.features.species_features import pandaren_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class PandarenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Pandaren",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = pandaren_features.SPEED  # Given by your species
        data.size = pandaren_features.SIZE  # Given by your species

        data.add_feature(pandaren_features.Bouncy())
        data.add_feature(pandaren_features.Darkvision())
        data.add_feature(pandaren_features.InnerPeace())
        data.add_feature(pandaren_features.QuakingPalm())
