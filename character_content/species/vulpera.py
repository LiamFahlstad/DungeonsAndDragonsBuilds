from rules.sourcebooks import Sourcebook
from character_content.features.species_features import vulpera_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class VulperaSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Vulpera",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = vulpera_features.SPEED  # Given by your species
        data.size = vulpera_features.SIZE  # Given by your species

        data.add_feature(vulpera_features.Darkvision())
        data.add_feature(vulpera_features.FireResistance())
        data.add_feature(vulpera_features.NoseForTrouble())
        data.add_feature(vulpera_features.VulperaNimbleness())
