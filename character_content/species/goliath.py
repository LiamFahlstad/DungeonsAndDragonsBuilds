from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from character_content.features.species_features import goliath_features
from character_content.species.species_builder import SpeciesBuilder


class GoliathSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        giant_ancestry_type: goliath_features.GiantAncestryType,
    ):
        self.giant_ancestry_type = giant_ancestry_type
        super().__init__(
            name="Goliath",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = goliath_features.SPEED  # Given by your species
        data.size = goliath_features.SIZE  # Given by your species

        data.add_feature(goliath_features.GiantAncestry(self.giant_ancestry_type))
        data.add_feature(goliath_features.LargeForm())
        data.add_feature(goliath_features.PowerfulBuild())
