from engine.character.grants import Grants
from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.abilities import Skill
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import reborn_features
from character_content.species.species_builder import SpeciesBuilder


class RebornSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        knowledge_skill: Skill,
        strange_endurance: DamageType,
    ):
        super().__init__(
            name="Reborn",
            source=Sourcebook.THE_HORRORS_WITHIN,
        )
        self.size = size
        self.knowledge_skill = knowledge_skill
        self.strange_endurance = strange_endurance

    def _grant(self, data: Grants) -> None:
        data.base_speed = reborn_features.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(reborn_features.EscapedDeath())
        data.add_feature(reborn_features.Everlasting())
        data.add_feature(reborn_features.RebornKnowledge())
        data.add_feature(reborn_features.RebornKnowledgeSkill(self.knowledge_skill))
        data.add_feature(reborn_features.StrangeEndurance(self.strange_endurance))
