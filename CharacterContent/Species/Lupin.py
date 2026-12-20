from Model.Grants import Grants
from core.definitions import CreatureSize, Skill, Sourcebook
from CharacterContent.Features.SpeciesFeatures import LupinFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder


class LupinSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        werewolf_instincts_skill: Skill,
    ):
        super().__init__(
            name="Lupin",
            source=Sourcebook.THE_HORRORS_WITHIN,
        )
        self.size = size
        self.werewolf_instincts_skill = werewolf_instincts_skill

    def _grant(self, data: Grants) -> None:
        data.base_speed = LupinFeatures.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(LupinFeatures.Darkvision())
        data.add_feature(LupinFeatures.FeralPounce())
        data.add_feature(LupinFeatures.Howl())
        data.add_feature(LupinFeatures.WerewolfInstincts(self.werewolf_instincts_skill))
