from engine.character.grants import Grants
from rules.creatures import CreatureSize
from rules.abilities import Skill
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import changeling_features
from character_content.species.species_builder import SpeciesBuilder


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
        data.base_speed = changeling_features.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(changeling_features.ChangelingInstincts(self.instinct_skills))
        data.add_feature(changeling_features.ShapeShifter())
