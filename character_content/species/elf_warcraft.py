from rules.abilities import Ability, Skill
from rules.sourcebooks import Sourcebook
from character_content.features.species_features import (
    elf_features,
    elf_warcraft_features,
)
from character_content.features.species_features.elf_warcraft_features import (
    AzerothElvenLineage,
)
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants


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
        data.base_speed = elf_warcraft_features.SPEED  # Given by your species
        data.size = elf_warcraft_features.SIZE  # Given by your species

        benefits = elf_warcraft_features.AZEROTH_ELVEN_LINEAGES[self.elven_lineage]
        data.add_feature(elf_features.Darkvision(benefits.darkvision))
        data.add_feature(
            elf_warcraft_features.AzerothElvenLineageTrait(
                self.elven_lineage, self.spell_casting_ability
            )
        )
        data.add_feature(elf_features.FeyAncestry())
        data.add_feature(elf_features.KeenSenses(self.skill_proficiency))
        data.add_feature(elf_features.Trance())

        if benefits.cantrip is not None:
            data.add_cantrip(benefits.cantrip, self.spell_casting_ability)
        if data.character_level >= elf_warcraft_features.FIRST_SPELL_LEVEL:
            data.add_spell(
                benefits.first_spell,
                self.spell_casting_ability,
                elf_warcraft_features.LINEAGE_SPELL_RULING,
            )
        if data.character_level >= elf_warcraft_features.SECOND_SPELL_LEVEL:
            data.add_spell(
                benefits.second_spell,
                self.spell_casting_ability,
                elf_warcraft_features.LINEAGE_SPELL_RULING,
            )
