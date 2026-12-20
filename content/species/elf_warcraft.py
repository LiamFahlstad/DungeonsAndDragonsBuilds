from dataclasses import dataclass
from enum import Enum
from content.spells import spell_classes as Spells
from rules.abilities import Ability, Skill
from rules.creatures import CreatureSize
from combat_effects.action_type import ActionType
from combat_effects.combat_effect import CombatEffect
from engine.features.feature import Feature
from engine.features.feature_text import Block, Facts, Paragraph, Table
from engine.features.improvements import SkillProficiency
from engine.spells.spell_list import SpellClass
from combat_effects.standard_action import StandardAction
from combat_effects.standard_action_effects import take_actions
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from rules.sourcebooks import Sourcebook
from content.species import elf
from content.species.species_builder import SpeciesBuilder, SpeciesGrants


SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species

# Elven Lineage: "Intelligence, Wisdom, or Charisma is your spellcasting
# ability for the spells you cast with this trait".
SPELLCASTING_ABILITIES = (Ability.INTELLIGENCE, Ability.WISDOM, Ability.CHARISMA)
# The character levels at which the lineage's two spells are learned.
FIRST_SPELL_LEVEL = 3
SECOND_SPELL_LEVEL = 5
LINEAGE_SPELL_RULING = "You always have that spell prepared. You can cast it once without a spell slot, and you regain the ability to cast it in that way when you finish a Long Rest. You can also cast the spell using any spell slots you have of the appropriate level."

_PRESTIDIGITATION_BENEFIT = "You know the Prestidigitation cantrip. Whenever you finish a Long Rest, you can replace that cantrip with a different cantrip from the Wizard spell list."


class AzerothElvenLineage(str, Enum):
    BLOOD_ELF = "Blood Elf"
    HIGH_ELF = "High Elf"
    NIGHT_ELF = "Night Elf"
    NIGHTBORNE = "Nightborne"
    VOID_ELF = "Void Elf"


@dataclass(frozen=True)
class ElvenLineageBenefits:
    """One row of the Azeroth Elven Lineages table. `cantrip` is None for a
    lineage whose level 1 benefit grants none (Night Elf)."""

    level_1_benefit: str
    darkvision: int
    cantrip: SpellClass | None
    first_spell: SpellClass
    second_spell: SpellClass


AZEROTH_ELVEN_LINEAGES: dict[AzerothElvenLineage, ElvenLineageBenefits] = {
    AzerothElvenLineage.BLOOD_ELF: ElvenLineageBenefits(
        _PRESTIDIGITATION_BENEFIT,
        60,
        Spells.Prestidigitation,
        Spells.DetectMagic,
        Spells.ArcaneVigor,
    ),
    AzerothElvenLineage.HIGH_ELF: ElvenLineageBenefits(
        _PRESTIDIGITATION_BENEFIT,
        60,
        Spells.Prestidigitation,
        Spells.DetectMagic,
        Spells.MistyStep,
    ),
    AzerothElvenLineage.NIGHT_ELF: ElvenLineageBenefits(
        "You have proficiency in the Stealth skill, and while you are in Dim Light or Darkness, you can take the Hide action as a Bonus Action.",
        60,
        None,
        Spells.Longstrider,
        Spells.PassWithoutTrace,
    ),
    AzerothElvenLineage.NIGHTBORNE: ElvenLineageBenefits(
        "The range of your Darkvision increases to 120 feet. You also know the Arcane Pulse cantrip.",
        120,
        Spells.ArcanePulse,
        Spells.FaerieFire,
        Spells.Darkness,
    ),
    AzerothElvenLineage.VOID_ELF: ElvenLineageBenefits(
        "The range of your Darkvision increases to 120 feet. You also know the Mind Sliver cantrip.",
        120,
        Spells.MindSliver,
        Spells.EntropicEmbrace,
        Spells.MistyStep,
    ),
}


class AzerothElvenLineageTrait(Feature):
    """The lineage's level 1 benefit and its spell table. The builder grants
    the Darkvision, the cantrip and the spells themselves; this card applies
    only the Night Elf's Stealth proficiency."""

    def __init__(self, lineage: AzerothElvenLineage, spell_casting_ability: Ability):
        if spell_casting_ability not in SPELLCASTING_ABILITIES:
            raise ValueError(
                f"Elven Lineage: the spellcasting ability is Intelligence, Wisdom or Charisma, not {spell_casting_ability.value}"
            )
        self.lineage = lineage
        self.spell_casting_ability = spell_casting_ability
        self.benefits = AZEROTH_ELVEN_LINEAGES[lineage]
        super().__init__(name="Elven Lineage", origin="Elf Trait")

    def apply(self, ledger_writer: LedgerWriter):
        if self.lineage == AzerothElvenLineage.NIGHT_ELF:
            SkillProficiency([Skill.STEALTH]).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        benefits = self.benefits
        rows = []
        if benefits.cantrip is not None:
            rows.append(("1", f"{benefits.cantrip.rules.name} (cantrip)"))
        rows.append((str(FIRST_SPELL_LEVEL), benefits.first_spell.rules.name))
        rows.append((str(SECOND_SPELL_LEVEL), benefits.second_spell.rules.name))
        return [
            Paragraph(f"{self.lineage.value}: {benefits.level_1_benefit}"),
            Table(("Character level", "Spell"), tuple(rows)),
            Facts(
                (
                    (
                        "Level 3 and 5 spells",
                        "Always prepared. Cast each once per Long Rest without a spell slot, or with your spell slots.",
                    ),
                    ("Spellcasting ability", self.spell_casting_ability.value),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        benefits = self.benefits
        return (
            f"You are part of the {self.lineage.value} lineage. {benefits.level_1_benefit}\n"
            f"When you reach character levels 3 and 5, you learn a higher-level spell: {benefits.first_spell.rules.name} at level 3 and {benefits.second_spell.rules.name} at level 5. {LINEAGE_SPELL_RULING}\n"
            f"{self.spell_casting_ability.value} is your spellcasting ability for the spells you cast with this trait."
        )

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The free castings of its level 3 and 5 spells, and the Night Elf's
        # Hide as a Bonus Action; the spells and the cantrip are in the
        # picker as spells.
        spells = []
        if character.character_level >= FIRST_SPELL_LEVEL:
            spells.append(self.benefits.first_spell.rules.name)
        if character.character_level >= SECOND_SPELL_LEVEL:
            spells.append(self.benefits.second_spell.rules.name)
        rows = [
            CombatEffect(
                name=f"{spell} (Elven Lineage)",
                spell=spell,
                uses_per_long_rest=1,
                notes=(
                    "Without a spell slot. Once it's used, cast the spell with"
                    " a slot until a Long Rest.",
                ),
            )
            for spell in spells
        ]
        if self.lineage == AzerothElvenLineage.NIGHT_ELF:
            rows.append(
                take_actions(
                    "Elven Lineage: Hide",
                    StandardAction.HIDE,
                    action_type=ActionType.BONUS_ACTION,
                    notes=("Only while you're in Dim Light or Darkness.",),
                )
            )
        return rows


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
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        benefits = AZEROTH_ELVEN_LINEAGES[self.elven_lineage]
        data.add_feature(elf.Darkvision(benefits.darkvision))
        data.add_feature(
            AzerothElvenLineageTrait(
                self.elven_lineage, self.spell_casting_ability
            )
        )
        data.add_feature(elf.FeyAncestry())
        data.add_feature(elf.KeenSenses(self.skill_proficiency))
        data.add_feature(elf.Trance())

        if benefits.cantrip is not None:
            data.add_cantrip(benefits.cantrip, self.spell_casting_ability)
        if data.character_level >= FIRST_SPELL_LEVEL:
            data.add_spell(
                benefits.first_spell,
                self.spell_casting_ability,
                LINEAGE_SPELL_RULING,
            )
        if data.character_level >= SECOND_SPELL_LEVEL:
            data.add_spell(
                benefits.second_spell,
                self.spell_casting_ability,
                LINEAGE_SPELL_RULING,
            )
