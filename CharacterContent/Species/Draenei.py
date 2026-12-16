from Core.Definitions import Ability, Sourcebook
from CharacterContent.Features.SpeciesFeatures import DraeneiFeatures
from CharacterContent.Features.SpeciesFeatures.DraeneiFeatures import DraeneiLineage
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class DraeneiSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        eredar_lineage: DraeneiLineage,
        spell_casting_ability: Ability,
    ):
        self.eredar_lineage = eredar_lineage
        self.spell_casting_ability = spell_casting_ability
        super().__init__(
            name="Draenei",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = DraeneiFeatures.SPEED  # Given by your species
        data.size = DraeneiFeatures.SIZE  # Given by your species

        data.add_feature(DraeneiFeatures.Darkvision())
        data.add_feature(
            DraeneiFeatures.EredarLineage(
                self.eredar_lineage, self.spell_casting_ability
            )
        )
        data.add_feature(DraeneiFeatures.HeroicPresence())

        benefits = DraeneiFeatures.EREDAR_LINEAGES[self.eredar_lineage]
        data.add_cantrip(benefits.cantrip, self.spell_casting_ability)
        if data.character_level >= DraeneiFeatures.FIRST_SPELL_LEVEL:
            data.add_spell(
                benefits.first_spell,
                self.spell_casting_ability,
                DraeneiFeatures.LINEAGE_SPELL_RULING,
            )
        if data.character_level >= DraeneiFeatures.SECOND_SPELL_LEVEL:
            data.add_spell(
                benefits.second_spell,
                self.spell_casting_ability,
                DraeneiFeatures.LINEAGE_SPELL_RULING,
            )
