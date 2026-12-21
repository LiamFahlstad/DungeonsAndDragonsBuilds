from rules.conditions import Condition
from rules.creatures import CreatureSize, Sense
from rules.abilities import Skill
from combat_effects.modifiers import D20Mode, D20Test, Modifier, RollMode
from engine.features.feature import Feature, FeatureTrigger
from engine.features.improvements import SkillProficiencyChoice, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from enum import Enum
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants
from content.spells import spell_classes as Spells

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class Darkvision(Feature):
    def __init__(self, distance: int):
        self.distance = distance
        super().__init__(
            name="Darkvision", origin="Elf Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, self.distance)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", f"{self.distance} feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You have Darkvision with a range of {self.distance} feet."


class FeyAncestry(Feature):
    def __init__(self):
        super().__init__(name="Fey Ancestry", origin="Elf Trait", usage_tags=["buff"])

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "Advantage on saving throws you make to avoid or end the Charmed
        # condition."
        return (
            D20Mode(
                (D20Test.SAVING_THROW,),
                RollMode.ADVANTAGE,
                against_conditions=(Condition.CHARMED,),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Advantage",
                        "On saving throws to avoid or end the Charmed condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = "You have Advantage on saving throws you make to avoid or end the Charmed condition."
        return text


class KeenSenses(Feature):
    def __init__(self, skill: Skill):
        super().__init__(
            name="Keen Senses", origin="Elf Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._choice = SkillProficiencyChoice(
            [skill],
            [Skill.SURVIVAL, Skill.PERCEPTION, Skill.INSIGHT],
            count=1,
            error_prefix="KeenSenses",
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiency", self._choice.skills[0].value),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You have proficiency in the {self._choice.skills[0].value} skill."


class Trance(Feature):
    def __init__(self):
        super().__init__(name="Trance", origin="Elf Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Sleep",
                        "You don't need to sleep, and magic can't put you to sleep",
                    ),
                    (
                        "Long Rest",
                        "Finish one in 4 hours of trancelike meditation, during which you stay conscious",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        text = "You don't need to sleep, and magic can't put you to sleep. You can finish a Long Rest in 4 hours if you spend those hours in a trancelike meditation, during which you retain consciousness."
        return text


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
        skill_proficiency: Skill,
    ):
        self.elven_lineage = elven_lineage
        self.skill_proficiency = skill_proficiency
        super().__init__(
            name="Elf",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(FeyAncestry())
        data.add_feature(KeenSenses(self.skill_proficiency))
        data.add_feature(Trance())

        additional_ruling = "You always have that spell prepared. You can cast it once without a spell slot, and you regain the ability to cast it in that way when you finish a Long Rest. You can also cast the spell using any spell slots you have of the appropriate level."

        if self.elven_lineage == ElvenLineage.DROW:
            data.add_feature(Darkvision(120))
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
            data.add_feature(Darkvision(60))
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
            data.add_feature(Darkvision(60))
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
            data.add_feature(Darkvision(60))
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
            data.add_feature(Darkvision(120))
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
