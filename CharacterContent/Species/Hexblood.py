from model.grants import Grants
from core.definitions import Ability, CreatureSize, Sourcebook
from CharacterContent.Features.SpeciesFeatures import HexbloodFeatures
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder
from CharacterContent.Spells import SpellClasses as Spells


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
        data.base_speed = HexbloodFeatures.SPEED  # Given by your species
        data.size = self.size  # Given by your species

        data.add_feature(HexbloodFeatures.Darkvision())
        data.add_feature(HexbloodFeatures.EerieToken())
        data.add_feature(HexbloodFeatures.HexMagic())
        data.add_spell(Spells.DisguiseSelf, self.spell_casting_ability)
        data.add_spell(Spells.Hex, self.spell_casting_ability)
