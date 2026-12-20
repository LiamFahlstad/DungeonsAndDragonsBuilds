from rules.sourcebooks import Sourcebook
from character_content.features.species_features import dracthyr_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class DracthyrSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Dracthyr",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = dracthyr_features.SPEED  # Given by your species
        data.size = dracthyr_features.SIZE  # Given by your species

        data.add_feature(dracthyr_features.Darkvision())
        data.add_feature(dracthyr_features.GlidingWings())
        data.add_feature(dracthyr_features.NaturalWeaponry())
        data.add_feature(dracthyr_features.Visage())
        if data.character_level >= dracthyr_features.DRACONIC_FLIGHT_LEVEL:
            data.add_feature(dracthyr_features.DraconicFlight())
