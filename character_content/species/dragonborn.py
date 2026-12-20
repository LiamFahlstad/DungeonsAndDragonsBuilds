from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from character_content.features.species_features import dragonborn_features
from character_content.species.species_builder import SpeciesBuilder


class DragonbornSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        dragon_ancestry_color: dragonborn_features.DragonColor,
    ):
        self.dragon_ancestry_color = dragon_ancestry_color
        super().__init__(
            name="Dragonborn",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = dragonborn_features.SPEED  # Given by your species
        data.size = dragonborn_features.SIZE  # Given by your species

        data.add_feature(dragonborn_features.BreathWeapon(self.dragon_ancestry_color))
        data.add_feature(
            dragonborn_features.DamageResistance(self.dragon_ancestry_color)
        )
        data.add_feature(dragonborn_features.DraconicFlight())
