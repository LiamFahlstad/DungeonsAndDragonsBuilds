from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import forsaken_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class ForsakenSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
    ):
        if size not in forsaken_features.SIZES:
            raise ValueError(f"A Forsaken is Medium or Small, not {size.value}")
        self.size = size
        super().__init__(
            name="Forsaken",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = forsaken_features.SPEED  # Given by your species
        data.size = self.size  # Chosen when you select this species

        data.add_feature(forsaken_features.Darkvision())
        data.add_feature(forsaken_features.DeathlyEndurance())
        data.add_feature(forsaken_features.Everlasting())
        data.add_feature(forsaken_features.TouchOfTheGrave())
        data.add_feature(forsaken_features.WillOfTheForsaken())
