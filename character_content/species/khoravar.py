from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import khoravar_features
from character_content.species.species_builder import SpeciesBuilder
from character_content.spells import spell_classes as Spells


class KhoravarSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        skill_versatility: Skill,
        spell_casting_ability: Ability,
    ):
        super().__init__(
            name="Khoravar",
            source=Sourcebook.HEROES_OF_EBERRON,
        )
        assert size in [
            CreatureSize.SMALL,
            CreatureSize.MEDIUM,
        ], "Khoravar can only be Small or Medium size."
        self.size = size
        self.skill_versatility = skill_versatility
        assert spell_casting_ability in [
            Ability.INTELLIGENCE,
            Ability.WISDOM,
            Ability.CHARISMA,
        ], "Fey Gift uses Intelligence, Wisdom, or Charisma."
        self.spell_casting_ability = spell_casting_ability

    def _grant(self, data: Grants) -> None:
        data.base_speed = khoravar_features.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(khoravar_features.Darkvision(60))
        data.add_feature(khoravar_features.FeyAncestry())
        data.add_feature(khoravar_features.FeyGift())
        data.add_cantrip(Spells.Friends, self.spell_casting_ability)
        data.add_feature(khoravar_features.LethargyResilience())
        data.add_feature(khoravar_features.SkillVersatility(self.skill_versatility))
