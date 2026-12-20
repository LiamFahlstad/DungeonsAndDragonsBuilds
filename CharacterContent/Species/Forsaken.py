from core.definitions import CreatureSize, Sourcebook
from CharacterContent.Features.SpeciesFeatures import ForsakenFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class ForsakenSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
    ):
        if size not in ForsakenFeatures.SIZES:
            raise ValueError(f"A Forsaken is Medium or Small, not {size.value}")
        self.size = size
        super().__init__(
            name="Forsaken",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = ForsakenFeatures.SPEED  # Given by your species
        data.size = self.size  # Chosen when you select this species

        data.add_feature(ForsakenFeatures.Darkvision())
        data.add_feature(ForsakenFeatures.DeathlyEndurance())
        data.add_feature(ForsakenFeatures.Everlasting())
        data.add_feature(ForsakenFeatures.TouchOfTheGrave())
        data.add_feature(ForsakenFeatures.WillOfTheForsaken())
