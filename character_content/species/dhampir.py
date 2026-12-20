from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import dhampir_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


class DhampirSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
    ):
        super().__init__(
            name="Dhampir",
            source=Sourcebook.THE_HORRORS_WITHIN,
        )
        self.size = size

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = dhampir_features.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(dhampir_features.Darkvision())
        data.add_feature(dhampir_features.SpiderClimb(data.character_level))
        data.add_feature(dhampir_features.TraceOfUndeath())
        data.add_feature(dhampir_features.VampiricBite())
