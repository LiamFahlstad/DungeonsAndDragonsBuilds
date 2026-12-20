from rules.abilities import Ability
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import draenei_features
from character_content.features.species_features.draenei_features import DraeneiLineage
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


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
        data.base_speed = draenei_features.SPEED  # Given by your species
        data.size = draenei_features.SIZE  # Given by your species

        data.add_feature(draenei_features.Darkvision())
        data.add_feature(
            draenei_features.EredarLineage(
                self.eredar_lineage, self.spell_casting_ability
            )
        )
        data.add_feature(draenei_features.HeroicPresence())

        benefits = draenei_features.EREDAR_LINEAGES[self.eredar_lineage]
        data.add_cantrip(benefits.cantrip, self.spell_casting_ability)
        if data.character_level >= draenei_features.FIRST_SPELL_LEVEL:
            data.add_spell(
                benefits.first_spell,
                self.spell_casting_ability,
                draenei_features.LINEAGE_SPELL_RULING,
            )
        if data.character_level >= draenei_features.SECOND_SPELL_LEVEL:
            data.add_spell(
                benefits.second_spell,
                self.spell_casting_ability,
                draenei_features.LINEAGE_SPELL_RULING,
            )
