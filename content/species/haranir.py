from content.spells import spell_classes as Spells
from rules.creatures import CreatureSize, Sense
from rules.abilities import Skill
from combat_effects.combat_effect import CombatEffect
from engine.features.feature import Feature, FeatureTrigger
from engine.features.improvements import GrantSense, SkillProficiency
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants

SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species

# The character levels at which Haranir Magic grants its two spells.
ENTANGLE_LEVEL = 3
SPIKE_GROWTH_LEVEL = 5

HARANIR_MAGIC_RULING = "You always have it prepared. You can cast it once without a spell slot, and you regain the ability to cast it in that way when you finish a Long Rest. You can also cast the spell using any spell slots you have of the appropriate level."


class Darkvision(Feature):
    def __init__(self):
        super().__init__(
            name="Darkvision", origin="Haranir Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._sense = GrantSense(Sense.DARKVISION, 120)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", "120 feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You have Darkvision with a range of 120 feet."


class GiftOfTheWorldTrees(Feature):
    def __init__(self):
        super().__init__(
            name="Gift of the World Trees",
            origin="Haranir Trait",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._proficiency = SkillProficiency([Skill.NATURE, Skill.SURVIVAL])

    def apply(self, ledger_writer: LedgerWriter):
        self._proficiency.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiencies", "Nature and Survival"),))]

    def get_description(self, character: CharacterView) -> str:
        return "Because of your supernatural connection to the world trees, you have proficiency in the Nature and Survival skills."


class HaranirMagic(Feature):
    """The card for the trait; the builder grants its spells."""

    def __init__(self):
        super().__init__(name="Haranir Magic", origin="Haranir Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You know these spells at the character levels shown."),
            Table(
                ("Character level", "Spell"),
                (
                    ("1", "Druidcraft and Thorn Whip (cantrips)"),
                    (str(ENTANGLE_LEVEL), "Entangle"),
                    (str(SPIKE_GROWTH_LEVEL), "Spike Growth"),
                ),
            ),
            Facts(
                (
                    (
                        "Entangle and Spike Growth",
                        "Always prepared. Cast each once per Long Rest without a spell slot, or with your spell slots.",
                    ),
                    (
                        "Spellcasting ability",
                        "Intelligence, Wisdom, or Charisma (chosen with this species)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return (
            "You know the Druidcraft and Thorn Whip cantrips.\n"
            f"When you reach character level {ENTANGLE_LEVEL}, you learn the Entangle spell. "
            + HARANIR_MAGIC_RULING
            + "\n"
            f"When you reach character level {SPIKE_GROWTH_LEVEL}, you also always have the Spike Growth spell prepared and can cast it the same way.\n"
            "Intelligence, Wisdom, or Charisma is your spellcasting ability for the spells you cast with this trait (choose the ability when you select this species)."
        )

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The free castings of Entangle and Spike Growth; the spells and the
        # cantrips are in the picker as spells.
        spells = []
        if character.character_level >= ENTANGLE_LEVEL:
            spells.append(Spells.Entangle.rules.name)
        if character.character_level >= SPIKE_GROWTH_LEVEL:
            spells.append(Spells.SpikeGrowth.rules.name)
        return [
            CombatEffect(
                name=f"{spell} (Haranir Magic)",
                spell=spell,
                uses_per_long_rest=1,
                notes=(
                    "Without a spell slot. Once it's used, cast the spell with"
                    " a slot until a Long Rest.",
                ),
            )
            for spell in spells
        ]


class HaranirSpeciesBuilder(SpeciesBuilder):
    def __init__(self):
        super().__init__(
            name="Haranir",
            source=Sourcebook.WORLD_OF_WARCRAFT,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision())
        data.add_feature(GiftOfTheWorldTrees())
        data.add_feature(HaranirMagic())

        data.add_cantrip(Spells.Druidcraft, data.spell_casting_ability)
        data.add_cantrip(Spells.ThornWhip, data.spell_casting_ability)
        if data.character_level >= ENTANGLE_LEVEL:
            data.add_spell(
                Spells.Entangle,
                data.spell_casting_ability,
                HARANIR_MAGIC_RULING,
            )
        if data.character_level >= SPIKE_GROWTH_LEVEL:
            data.add_spell(
                Spells.SpikeGrowth,
                data.spell_casting_ability,
                HARANIR_MAGIC_RULING,
            )
