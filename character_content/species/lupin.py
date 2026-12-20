from engine.character.grants import Grants
from rules.creatures import CreatureSize
from rules.abilities import Skill
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import lupin_features
from character_content.species.species_builder import SpeciesBuilder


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
        data.base_speed = lupin_features.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(lupin_features.Darkvision())
        data.add_feature(lupin_features.FeralPounce())
        data.add_feature(lupin_features.Howl())
        data.add_feature(
            lupin_features.WerewolfInstincts(self.werewolf_instincts_skill)
        )
