from Model.Grants import Grants
from core.definitions import Skill, Sourcebook
from CharacterContent.Features.SpeciesFeatures import WarForgedFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder


class WarforgedSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        skill: Skill,
    ):
        super().__init__(
            name="WarForged",
            source=Sourcebook.HEROES_OF_EBERRON,
        )
        self.skill = skill

    def _grant(self, data: Grants) -> None:
        data.base_speed = WarForgedFeatures.SPEED  # Given by your species
        data.size = WarForgedFeatures.SIZE  # Given by your species

        data.add_feature(WarForgedFeatures.ConstructResilience())
        data.add_feature(WarForgedFeatures.SentrysRest())
        data.add_feature(WarForgedFeatures.Tireless())
        data.add_feature(WarForgedFeatures.IntegratedProtection())
        data.add_feature(WarForgedFeatures.SpecializedDesign(self.skill))
