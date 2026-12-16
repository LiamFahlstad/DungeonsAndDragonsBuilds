from Model.Grants import Grants
from Core.Definitions import CreatureSize, Skill, Sourcebook
from CharacterContent.Features.SpeciesFeatures import ChangelingFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder


class ChangelingSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        instinct_skills: list[Skill],
    ):
        super().__init__(
            name="Changeling",
            source=Sourcebook.HEROES_OF_EBERRON,
        )
        self.size = size
        self.instinct_skills = instinct_skills

    def _grant(self, data: Grants) -> None:
        data.base_speed = ChangelingFeatures.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(ChangelingFeatures.ChangelingInstincts(self.instinct_skills))
        data.add_feature(ChangelingFeatures.ShapeShifter())
