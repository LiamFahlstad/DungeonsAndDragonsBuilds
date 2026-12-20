from engine.character.grants import Grants
from rules.abilities import Skill
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import war_forged_features
from character_content.species.species_builder import SpeciesBuilder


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
        data.base_speed = war_forged_features.SPEED  # Given by your species
        data.size = war_forged_features.SIZE  # Given by your species

        data.add_feature(war_forged_features.ConstructResilience())
        data.add_feature(war_forged_features.SentrysRest())
        data.add_feature(war_forged_features.Tireless())
        data.add_feature(war_forged_features.IntegratedProtection())
        data.add_feature(war_forged_features.SpecializedDesign(self.skill))
