from rules.sourcebooks import Sourcebook
from character_content.features.species_features import earthen_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class EarthenSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Earthen",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = earthen_features.SPEED  # Given by your species
        data.size = earthen_features.SIZE  # Given by your species

        data.add_feature(earthen_features.AzeriteSurge())
        data.add_feature(earthen_features.Darkvision())
        data.add_feature(earthen_features.EarthenResilience())
        data.add_feature(earthen_features.IngestMinerals())
        data.add_feature(earthen_features.QuietContemplation())
