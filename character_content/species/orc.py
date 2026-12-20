from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from character_content.features.species_features import orc_features
from character_content.species.species_builder import SpeciesBuilder


class OrcSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
    ):
        super().__init__(
            name="Orc",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = orc_features.SPEED  # Given by your species
        data.size = orc_features.SIZE  # Given by your species

        data.add_feature(orc_features.Darkvision())
        data.add_feature(orc_features.AdrenalineRush())
        data.add_feature(orc_features.RelentlessEndurance())
