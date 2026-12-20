from core.definitions import Sourcebook
from Model.Grants import Grants
from CharacterContent.Features.SpeciesFeatures import DragonbornFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder


class DragonbornSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        dragon_ancestry_color: DragonbornFeatures.DragonColor,
    ):
        self.dragon_ancestry_color = dragon_ancestry_color
        super().__init__(
            name="Dragonborn",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = DragonbornFeatures.SPEED  # Given by your species
        data.size = DragonbornFeatures.SIZE  # Given by your species

        data.add_feature(DragonbornFeatures.BreathWeapon(self.dragon_ancestry_color))
        data.add_feature(
            DragonbornFeatures.DamageResistance(self.dragon_ancestry_color)
        )
        data.add_feature(DragonbornFeatures.DraconicFlight())
