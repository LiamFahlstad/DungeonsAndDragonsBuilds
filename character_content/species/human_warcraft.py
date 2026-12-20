from core.definitions import Sourcebook
import core.definitions as Definitions
from character_content.features.character_feats import origin_feats
from character_content.features.species_features import human_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants

# "Medium (about 4-7 feet tall) or Small (about 2-4 feet tall), chosen when
# you select this species."
HUMAN_SIZES = (Definitions.CreatureSize.MEDIUM, Definitions.CreatureSize.SMALL)


class HumanWarcraftSpeciesBuilder(SpeciesBuilder):
    """World of Warcraft's Human has the Player's Handbook Human traits. Its
    national Origin feats (Arathi Heritage, Child of the Sea, Will to
    Survive) are among the Origin feats Versatile can pick."""

    def __init__(
        self,
        origin_feat: origin_feats.OriginFeat,
        skill_proficiency: Definitions.Skill,
        size: Definitions.CreatureSize = Definitions.CreatureSize.MEDIUM,
    ):
        if size not in HUMAN_SIZES:
            raise ValueError(f"A Human is Medium or Small, not {size.value}.")
        self.origin_feat = origin_feat
        self.skill_proficiency = skill_proficiency
        self.size = size
        super().__init__(
            name="Human (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = human_features.SPEED  # Given by your species
        data.size = self.size  # Chosen when you select this species

        data.add_feature(human_features.Resourceful())
        data.add_feature(human_features.Skillful(self.skill_proficiency))
        data.add_feature(human_features.Versatile())

        self.origin_feat.grant_to(data)
