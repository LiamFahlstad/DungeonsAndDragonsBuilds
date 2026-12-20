from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from character_content.features.species_features import halfling_features
from character_content.species.species_builder import SpeciesBuilder


class HalflingSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Halfling",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = halfling_features.SPEED  # Given by your species
        data.size = halfling_features.SIZE  # Given by your species

        data.add_feature(halfling_features.Brave())
        data.add_feature(halfling_features.Luck())
        data.add_feature(halfling_features.HalflingNimbleness())
        data.add_feature(halfling_features.NaturallyStealthy())
