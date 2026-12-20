from core.definitions import Sourcebook
from model.grants import Grants
import core.definitions as Definitions
from character_content.features.character_feats import origin_feats
from character_content.features.species_features import human_features
from character_content.species.species_builder import SpeciesBuilder


class HumanSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        origin_feat: origin_feats.OriginFeat,
        skill_proficiency: Definitions.Skill,
    ):
        self.origin_feat = origin_feat
        self.skill_proficiency = skill_proficiency
        super().__init__(
            name="Human",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = human_features.SPEED  # Given by your species
        data.size = human_features.SIZE  # Given by your species

        data.add_feature(human_features.Resourceful())
        data.add_feature(human_features.Skillful(self.skill_proficiency))
        data.add_feature(human_features.Versatile())

        self.origin_feat.grant_to(data)
