from dataclasses import dataclass
from enum import Enum
from content.spells import spell_classes as Spells
from rules.abilities import Ability
from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from combat_effects.combat_effect import CombatEffect
from engine.features.feature import (
    Feature,
    FeatureUses,
    RegainedOn,
    FeatureTarget,
    FeatureTrigger,
)
from engine.features.improvements import DamageResistance, GrantSense
from engine.spells.spell_list import SpellClass
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species

# Eredar Lineage: "Intelligence, Wisdom, or Charisma is your spellcasting
# ability for the spells you cast with this trait".
SPELLCASTING_ABILITIES = (Ability.INTELLIGENCE, Ability.WISDOM, Ability.CHARISMA)
# The character levels at which the lineage's two spells are learned.
FIRST_SPELL_LEVEL = 3
SECOND_SPELL_LEVEL = 5
LINEAGE_SPELL_RULING = "You always have that spell prepared. You can cast it once without a spell slot, and you regain the ability to cast it in that way when you finish a Long Rest. You can also cast it using any spell slots you have of the appropriate level."


class DraeneiLineage(str, Enum):
    DRAENEI = "Draenei"
    KROKUL = "Krokul"
    LIGHTFORGED = "Lightforged"
    MANARI = "Man'ari"


@dataclass(frozen=True)
class EredarLineageBenefits:
    """One row of the Eredar Lineages table."""

    resistance: DamageType
    cantrip: SpellClass
    first_spell: SpellClass
    second_spell: SpellClass


EREDAR_LINEAGES: dict[DraeneiLineage, EredarLineageBenefits] = {
    DraeneiLineage.DRAENEI: EredarLineageBenefits(
        DamageType.NECROTIC,
        Spells.SpareTheDying,
        Spells.HealingWord,
        Spells.PrayerOfHealing,
    ),
    DraeneiLineage.KROKUL: EredarLineageBenefits(
        DamageType.POISON,
        Spells.PoisonSpray,
        Spells.RayOfSickness,
        Spells.HoldPerson,
    ),
    DraeneiLineage.LIGHTFORGED: EredarLineageBenefits(
        DamageType.RADIANT,
        Spells.SacredFlame,
        Spells.GuidingBolt,
        Spells.Aid,
    ),
    DraeneiLineage.MANARI: EredarLineageBenefits(
        DamageType.FIRE,
        Spells.FireBolt,
        Spells.HellishRebuke,
        Spells.Darkness,
    ),
}


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Draenei Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "60 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 60 feet."


class EredarLineage(Feature):
    """The lineage's Resistance and its spell table. The builder grants the
    cantrip and the spells themselves, at the character levels shown."""

    def __init__(self, lineage: DraeneiLineage, spell_casting_ability: Ability):
        if spell_casting_ability not in SPELLCASTING_ABILITIES:
            raise ValueError(
                f"Eredar Lineage: the spellcasting ability is Intelligence, Wisdom or Charisma, not {spell_casting_ability.value}"
            )
        self.lineage = lineage
        self.spell_casting_ability = spell_casting_ability
        self.benefits = EREDAR_LINEAGES[lineage]
        super().__init__(
            name="Eredar Lineage", origin="Draenei Trait", usage_tags=["buff"]
        )
        self._resistance = DamageResistance(self.benefits.resistance)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        benefits = self.benefits
        return [
            Paragraph(
                f"Your {self.lineage.value} lineage grants you supernatural abilities."
            ),
            Facts(
                (
                    ("Resistance", f"{benefits.resistance.value} damage"),
                    (
                        "Spellcasting ability",
                        self.spell_casting_ability.value,
                    ),
                )
            ),
            Table(
                ("Character level", "Spell"),
                (
                    ("1", f"{benefits.cantrip.rules.name} (cantrip)"),
                    (str(FIRST_SPELL_LEVEL), benefits.first_spell.rules.name),
                    (str(SECOND_SPELL_LEVEL), benefits.second_spell.rules.name),
                ),
            ),
            Facts(
                (
                    (
                        "Level 3 and 5 spells",
                        "Always prepared. Cast each once per Long Rest without a spell slot, or with your spell slots.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        benefits = self.benefits
        return (
            f"You are part of the {self.lineage.value} lineage. You have Resistance to {benefits.resistance.value} damage. You also know the {benefits.cantrip.rules.name} cantrip.\n"
            f"When you reach character levels 3 and 5, you learn a higher-level spell: {benefits.first_spell.rules.name} at level 3 and {benefits.second_spell.rules.name} at level 5. {LINEAGE_SPELL_RULING}\n"
            f"{self.spell_casting_ability.value} is your spellcasting ability for the spells you cast with this trait."
        )

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The free castings of its level 3 and 5 spells; the spells and the
        # cantrip are in the picker as spells, and its Resistance is on the
        # sheet.
        spells = []
        if character.character_level >= FIRST_SPELL_LEVEL:
            spells.append(self.benefits.first_spell.rules.name)
        if character.character_level >= SECOND_SPELL_LEVEL:
            spells.append(self.benefits.second_spell.rules.name)
        return [
            CombatEffect(
                name=f"{spell} (Eredar Lineage)",
                spell=spell,
                uses_per_long_rest=1,
                notes=(
                    "Without a spell slot. Once it's used, cast the spell with"
                    " a slot until a Long Rest.",
                ),
            )
            for spell in spells
        ]


class HeroicPresence(Feature):
    untriggered = "Casting a spell isn't an event a row can come with yet (CASTS_SPELL is data only), and Heroic Inspiration isn't tracked in the fight."

    def __init__(self):
        super().__init__(
            name="Heroic Presence",
            origin="Draenei Trait",
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.SHORT_OR_LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You cast a spell granted by your Eredar Lineage"),
                    ("Effect", "Gain Heroic Inspiration, if you don't have it"),
                    ("Limit", "Once per Short or Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell granted by your Eredar Lineage, if you don't have Heroic Inspiration, you gain it. You can gain Heroic Inspiration in this way once, and you regain the ability to do so when you finish a Short or Long Rest."

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Heroic Inspiration isn't tracked in the fight: nothing to apply.
        return []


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
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(EredarLineage(self.eredar_lineage, self.spell_casting_ability))
        data.add_feature(HeroicPresence())

        benefits = EREDAR_LINEAGES[self.eredar_lineage]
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
