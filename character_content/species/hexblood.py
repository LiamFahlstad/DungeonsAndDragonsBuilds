from engine.character.grants import Grants
from rules.abilities import Ability
from rules.creatures import CreatureSize
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import hexblood_features
from character_content.species.species_builder import SpeciesBuilder
from character_content.spells import spell_classes as Spells


class HexbloodSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        size: CreatureSize,
        spell_casting_ability: Ability,
    ):
        super().__init__(
            name="Hexblood",
            source=Sourcebook.THE_HORRORS_WITHIN,
        )
        self.size = size
        assert spell_casting_ability in [
            Ability.INTELLIGENCE,
            Ability.WISDOM,
            Ability.CHARISMA,
        ], "Hex Magic uses Intelligence, Wisdom, or Charisma."
        self.spell_casting_ability = spell_casting_ability

    def _grant(self, data: Grants) -> None:
        data.base_speed = hexblood_features.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(hexblood_features.Darkvision())
        data.add_feature(hexblood_features.EerieToken())
        data.add_feature(hexblood_features.HexMagic())
        data.add_spell(Spells.DisguiseSelf, self.spell_casting_ability)
        data.add_spell(Spells.Hex, self.spell_casting_ability)
