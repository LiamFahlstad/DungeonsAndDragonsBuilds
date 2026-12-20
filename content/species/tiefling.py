from engine.spells.spell_list import SpellClass
from rules.creatures import CreatureSize, Sense
from rules.damage import DamageType
from engine.features.feature import Feature
from engine.features.improvements import DamageResistance, GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from combat_effects.combat_effect import CombatEffect
from enum import Enum
from rules.sourcebooks import Sourcebook
from content.species.species_builder import SpeciesBuilder, SpeciesGrants
from content.spells import spell_classes as Spells


SPEED = 30  # Given by your species
SIZE = CreatureSize.MEDIUM  # Given by your species


class FiendishResistance(Feature):
    def __init__(self, damage_type: str):
        self.damage_type = damage_type
        super().__init__(
            name="Fiendish Resistance", origin="Tiefling Trait", usage_tags=["buff"]
        )
        self._resistance = DamageResistance(DamageType(damage_type))

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Resistance", f"{self.damage_type} damage"),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You have Resistance to {self.damage_type} damage."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its Resistance is its owner's own.
        return []


class Darkvision(Feature):
    def __init__(self, distance: int):
        self.distance = distance
        super().__init__(name="Darkvision", origin="Tiefling Trait")
        self._sense = GrantSense(Sense.DARKVISION, self.distance)

    def apply(self, ledger_writer: LedgerWriter):
        self._sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Darkvision", f"{self.distance} feet"),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You have Darkvision with a range of {self.distance} feet."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A sense: nothing to put on a creature.
        return []


class FiendishLegacy(Feature):
    def __init__(
        self,
        cantrip: SpellClass,
        spell_1: SpellClass | None,
        spell_2: SpellClass | None,
    ):
        self.cantrip = cantrip
        self.spell_1 = spell_1
        self.spell_2 = spell_2
        super().__init__(name="Fiendish Legacy", origin="Tiefling Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        chosen = (
            ("1", f"{self.cantrip.rules.name} (cantrip)"),
            (
                "3",
                (
                    self.spell_1.rules.name
                    if self.spell_1 is not None
                    else "Chosen at character level 3"
                ),
            ),
            (
                "5",
                (
                    self.spell_2.rules.name
                    if self.spell_2 is not None
                    else "Chosen at character level 5"
                ),
            ),
        )
        return [
            Paragraph(
                "Your fiendish legacy grants these spells at the character levels shown."
            ),
            Table(("Character level", "Spell"), chosen),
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
        text = f"You also know the '{self.cantrip.rules.name}' cantrip.\n"
        if self.spell_1 is not None and character.character_level >= 3:
            text += f"You always have the '{self.spell_1.rules.name}' spell prepared (from character level 3).\n"
        if self.spell_2 is not None and character.character_level >= 5:
            text += f"You always have the '{self.spell_2.rules.name}' spell prepared (from character level 5).\n"
        if character.character_level >= 3:
            text += "You can cast each of these spells once without a spell slot, and you regain the ability to cast it in that way when you finish a Long Rest. You can also cast them using any spell slots you have of the appropriate level.\n"
        return text

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The free castings of its level 1 and 2 spells; the spells (and the
        # cantrip) are in the picker as spells.
        spells = []
        if self.spell_1 is not None and character.character_level >= 3:
            spells.append(self.spell_1.rules.name)
        if self.spell_2 is not None and character.character_level >= 5:
            spells.append(self.spell_2.rules.name)
        return [
            CombatEffect(
                name=f"{spell} (Fiendish Legacy)",
                spell=spell,
                uses_per_long_rest=1,
                notes=(
                    "Without a spell slot. Once it's used, cast the spell with"
                    " a slot until a Long Rest.",
                ),
            )
            for spell in spells
        ]


class OtherworldlyPresence(Feature):
    def __init__(self):
        super().__init__(name="Otherworldly Presence", origin="Tiefling Trait")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Cantrip", "Thaumaturgy"),
                    (
                        "Spellcasting ability",
                        "The same one you use for your Fiendish Legacy trait",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You know the Thaumaturgy cantrip. When you cast it with this trait, the spell uses the same spellcasting ability you use for your Fiendish Legacy trait."

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Thaumaturgy, in the picker as a spell.
        return []


class FiendishLineage(str, Enum):
    ABYSSAL = "Abyssal"
    CHTHONIC = "Chthonic"
    Infernal = "Infernal"


class TieflingSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        fiendish_lineage: FiendishLineage,
    ):
        self.fiendish_lineage = fiendish_lineage
        super().__init__(
            name="Tiefling",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: SpeciesGrants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = SIZE  # Given by your species

        data.add_feature(Darkvision(60))
        data.add_feature(OtherworldlyPresence())
        data.add_cantrip(Spells.Thaumaturgy, data.spell_casting_ability)

        spell_1 = None
        spell_2 = None

        if self.fiendish_lineage == FiendishLineage.ABYSSAL:
            cantrip = Spells.PoisonSpray
            data.add_feature(FiendishResistance("Poison"))
            if data.character_level >= 3:
                spell_1 = Spells.RayOfSickness
            if data.character_level >= 5:
                spell_2 = Spells.HoldPerson

        elif self.fiendish_lineage == FiendishLineage.CHTHONIC:
            cantrip = Spells.ChillTouch
            data.add_feature(FiendishResistance("Necrotic"))
            if data.character_level >= 3:
                spell_1 = Spells.FalseLife
            if data.character_level >= 5:
                spell_2 = Spells.RayOfEnfeeblement

        elif self.fiendish_lineage == FiendishLineage.Infernal:
            cantrip = Spells.FireBolt
            data.add_feature(FiendishResistance("Fire"))
            if data.character_level >= 3:
                spell_1 = Spells.HellishRebuke
            if data.character_level >= 5:
                spell_2 = Spells.Darkness

        else:
            raise ValueError(f"Invalid fiendish lineage: {self.fiendish_lineage}")

        data.add_cantrip(cantrip, data.spell_casting_ability)
        if spell_1 is not None:
            data.add_spell(spell_1, data.spell_casting_ability)
        if spell_2 is not None:
            data.add_spell(spell_2, data.spell_casting_ability)
        data.add_feature(
            FiendishLegacy(
                cantrip=cantrip, spell_1=spell_1, spell_2=spell_2
            )
        )
