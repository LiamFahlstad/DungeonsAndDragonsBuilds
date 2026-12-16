from Core.Definitions import Ability, Skill, Sourcebook
from CharacterContent.Features.SpeciesFeatures import ElfFeatures, ElfWarcraftFeatures
from CharacterContent.Features.SpeciesFeatures.ElfWarcraftFeatures import (
    AzerothElvenLineage,
)
from CharacterContent.Species.SpeciesBuilder import SpeciesBuilder, SpeciesGrants


class ElfWarcraftSpeciesBuilder(SpeciesBuilder):
    """The World of Warcraft Elf. Fey Ancestry, Keen Senses, Trance and
    Darkvision are word for word the Player's Handbook Elf's; the lineages
    are Azeroth's."""

    def __init__(
        self,
        elven_lineage: AzerothElvenLineage,
        skill_proficiency: Skill,
        spell_casting_ability: Ability,
    ):
        self.elven_lineage = elven_lineage
        self.skill_proficiency = skill_proficiency
        self.spell_casting_ability = spell_casting_ability
        super().__init__(
            name="Elf (Warcraft)",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = ElfWarcraftFeatures.SPEED  # Given by your species
        data.size = ElfWarcraftFeatures.SIZE  # Given by your species

        benefits = ElfWarcraftFeatures.AZEROTH_ELVEN_LINEAGES[self.elven_lineage]
        data.add_feature(ElfFeatures.Darkvision(benefits.darkvision))
        data.add_feature(
            ElfWarcraftFeatures.AzerothElvenLineageTrait(
                self.elven_lineage, self.spell_casting_ability
            )
        )
        data.add_feature(ElfFeatures.FeyAncestry())
        data.add_feature(ElfFeatures.KeenSenses(self.skill_proficiency))
        data.add_feature(ElfFeatures.Trance())

        if benefits.cantrip is not None:
            data.add_cantrip(benefits.cantrip, self.spell_casting_ability)
        if data.character_level >= ElfWarcraftFeatures.FIRST_SPELL_LEVEL:
            data.add_spell(
                benefits.first_spell,
                self.spell_casting_ability,
                ElfWarcraftFeatures.LINEAGE_SPELL_RULING,
            )
        if data.character_level >= ElfWarcraftFeatures.SECOND_SPELL_LEVEL:
            data.add_spell(
                benefits.second_spell,
                self.spell_casting_ability,
                ElfWarcraftFeatures.LINEAGE_SPELL_RULING,
            )
