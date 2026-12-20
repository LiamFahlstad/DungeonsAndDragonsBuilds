from enum import Enum

from core.definitions import Sourcebook
import core.definitions as Definitions
from character_content.features.species_features import elf_features
from character_content.species.species_builder import SpeciesBuilder, SpeciesGrants
from character_content.spells import spell_classes as Spells


class ElvenLineage(str, Enum):
    HIGH_ELF = "High Elf"
    WOOD_ELF = "Wood Elf"
    DROW = "Drow"
    LORWYN_ELF = "Lorwyn Elf"
    SHADOWMOOR_ELF = "Shadowmoor Elf"


class ElfSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        elven_lineage: ElvenLineage,
        skill_proficiency: Definitions.Skill,
    ):
        self.elven_lineage = elven_lineage
        self.skill_proficiency = skill_proficiency
        super().__init__(
            name="Elf",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = elf_features.SPEED  # Given by your species
        data.size = elf_features.SIZE  # Given by your species

        data.add_feature(elf_features.FeyAncestry())
        data.add_feature(elf_features.KeenSenses(self.skill_proficiency))
        data.add_feature(elf_features.Trance())

        additional_ruling = "You always have that spell prepared. You can cast it once without a spell slot, and you regain the ability to cast it in that way when you finish a Long Rest. You can also cast the spell using any spell slots you have of the appropriate level."

        if self.elven_lineage == ElvenLineage.DROW:
            data.add_feature(elf_features.Darkvision(120))
            data.add_cantrip(Spells.DancingLights, data.spell_casting_ability)
            if data.character_level >= 3:
                data.add_spell(
                    Spells.FaerieFire,
                    data.spell_casting_ability,
                    additional_ruling,
                )
            if data.character_level >= 5:
                data.add_spell(
                    Spells.Darkness,
                    data.spell_casting_ability,
                    additional_ruling,
                )

        elif self.elven_lineage == ElvenLineage.HIGH_ELF:
            data.add_feature(elf_features.Darkvision(60))
            data.add_cantrip(Spells.Prestidigitation, data.spell_casting_ability)

            if data.character_level >= 3:
                data.add_spell(
                    Spells.DetectMagic,
                    data.spell_casting_ability,
                    additional_ruling,
                )
            if data.character_level >= 5:
                data.add_spell(
                    Spells.MistyStep,
                    data.spell_casting_ability,
                    additional_ruling,
                )

        elif self.elven_lineage == ElvenLineage.WOOD_ELF:
            data.add_feature(elf_features.Darkvision(60))
            data.add_cantrip(Spells.Druidcraft, data.spell_casting_ability)
            data.base_speed = 35
            if data.character_level >= 3:
                data.add_spell(
                    Spells.Longstrider,
                    data.spell_casting_ability,
                    additional_ruling,
                )
            if data.character_level >= 5:
                data.add_spell(
                    Spells.PassWithoutTrace,
                    data.spell_casting_ability,
                    additional_ruling,
                )

        elif self.elven_lineage == ElvenLineage.LORWYN_ELF:
            data.add_feature(elf_features.Darkvision(60))
            data.add_cantrip(Spells.ThornWhip, data.spell_casting_ability)
            if data.character_level >= 3:
                data.add_spell(
                    Spells.Command,
                    data.spell_casting_ability,
                    additional_ruling,
                )
            if data.character_level >= 5:
                data.add_spell(
                    Spells.Silence,
                    data.spell_casting_ability,
                    additional_ruling,
                )

        elif self.elven_lineage == ElvenLineage.SHADOWMOOR_ELF:
            data.add_feature(elf_features.Darkvision(120))
            data.add_cantrip(Spells.StarryWisp, data.spell_casting_ability)
            if data.character_level >= 3:
                data.add_spell(
                    Spells.Heroism,
                    data.spell_casting_ability,
                    additional_ruling,
                )
            if data.character_level >= 5:
                data.add_spell(
                    Spells.GentleRepose,
                    data.spell_casting_ability,
                    additional_ruling,
                )
