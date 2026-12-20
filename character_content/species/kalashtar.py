from engine.character.grants import Grants
from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import kalashtar_features
from character_content.species.species_builder import SpeciesBuilder


class KalashtarSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Kalashtar",
            source=Sourcebook.HEROES_OF_EBERRON,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = kalashtar_features.SPEED  # Given by your species
        data.size = CreatureSize.MEDIUM  # Given by your species

        data.add_feature(kalashtar_features.DualMind())
        data.add_feature(kalashtar_features.MentalDiscipline())
        data.add_feature(kalashtar_features.MindLink())
        data.add_feature(kalashtar_features.SeveredFromDreams())
