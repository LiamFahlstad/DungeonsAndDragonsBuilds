from Model.Grants import Grants
from Core.Definitions import CreatureSize, Skill, Sourcebook
from CharacterContent.Features.SpeciesFeatures import ShifterFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder


class ShifterSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        skill: Skill,
        size: CreatureSize,
        shifter_form: ShifterFeatures.ShiftForm,
    ):
        super().__init__(
            name="Shifter",
            source=Sourcebook.HEROES_OF_EBERRON,
        )
        self.skill = skill
        self.shifter_form = shifter_form
        assert size in [CreatureSize.MEDIUM, CreatureSize.SMALL]
        self.size = size

    def _grant(self, data: Grants) -> None:
        data.base_speed = ShifterFeatures.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(ShifterFeatures.Darkvision(60))
        data.add_feature(ShifterFeatures.Shifting(self.shifter_form))
        data.add_feature(ShifterFeatures.BestialInstincts(self.skill))
