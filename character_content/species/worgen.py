from rules.sourcebooks import Sourcebook
from character_content.features.species_features import worgen_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class WorgenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Worgen",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = worgen_features.SPEED  # Given by your species
        data.size = worgen_features.SIZE  # Given by your species

        data.add_feature(worgen_features.Darkflight())
        # It spends a use of Darkflight ("use that trait to shape-shift").
        data.add_feature(
            worgen_features.InstinctualShift(), extends=worgen_features.Darkflight
        )
