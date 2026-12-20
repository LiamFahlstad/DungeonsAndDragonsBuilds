from engine.character.grants import Grants
from rules.creatures import CreatureSize
from rules.abilities import Skill
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import shifter_features
from character_content.species.species_builder import SpeciesBuilder


class ShifterSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        skill: Skill,
        size: CreatureSize,
        shifter_form: shifter_features.ShiftForm,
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
        data.base_speed = shifter_features.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(shifter_features.Darkvision(60))
        data.add_feature(shifter_features.Shifting(self.shifter_form))
        data.add_feature(shifter_features.BestialInstincts(self.skill))
