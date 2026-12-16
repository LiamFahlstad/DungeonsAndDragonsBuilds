from Core.Definitions import Sourcebook
import Core.Definitions as Definitions
from CharacterContent.Features.CharacterFeats import OriginFeats
from CharacterContent.Features.SpeciesFeatures import HumanFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants

# "Medium (about 4-7 feet tall) or Small (about 2-4 feet tall), chosen when
# you select this species."
HUMAN_SIZES = (Definitions.CreatureSize.MEDIUM, Definitions.CreatureSize.SMALL)


class HumanWarcraftSpeciesBuilder(SpeciesBuilder):
    """World of Warcraft's Human has the Player's Handbook Human traits. Its
    national Origin feats (Arathi Heritage, Child of the Sea, Will to
    Survive) are among the Origin feats Versatile can pick."""

    def __init__(
        self,
        origin_feat: OriginFeats.OriginFeat,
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
        data.base_speed = HumanFeatures.SPEED  # Given by your species
        data.size = self.size  # Chosen when you select this species

        data.add_feature(HumanFeatures.Resourceful())
        data.add_feature(HumanFeatures.Skillful(self.skill_proficiency))
        data.add_feature(HumanFeatures.Versatile())

        self.origin_feat.grant_to(data)
