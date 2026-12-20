from model.grants import Grants
from core.definitions import CreatureSize, Sourcebook
from CharacterContent.Features.SpeciesFeatures import KalashtarFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder


class KalashtarSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Kalashtar",
            source=Sourcebook.HEROES_OF_EBERRON,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = KalashtarFeatures.SPEED  # Given by your species
        data.size = CreatureSize.MEDIUM  # Given by your species

        data.add_feature(KalashtarFeatures.DualMind())
        data.add_feature(KalashtarFeatures.MentalDiscipline())
        data.add_feature(KalashtarFeatures.MindLink())
        data.add_feature(KalashtarFeatures.SeveredFromDreams())
