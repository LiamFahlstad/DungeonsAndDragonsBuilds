import core.definitions as Definitions
from model.content.feature import Feature
from core.spellcasting_rules import CasterType
from model.ledger.ledger_writer import LedgerWriter
from model.view import CharacterView
from model.content.feature_text import Block, Facts, Paragraph


class SpellSlots(Feature):
    def __init__(
        self, caster_type: CasterType, character_class: Definitions.CharacterClass
    ) -> None:
        self.caster_type = caster_type
        self.character_class = character_class
        super().__init__(
            name="Spell Slots",
            origin=f"{character_class.value} Spellcasting",
            passive=True,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        progression = {
            CasterType.FULL_CASTER: ("Full caster", "From the full caster table"),
            CasterType.HALF_CASTER: (
                "Half caster",
                "From half your class level (rounded up)",
            ),
            CasterType.WARLOCK_CASTER: (
                "Pact Magic",
                "Pact Magic slots, regained on a Short or Long Rest",
            ),
            CasterType.THIRD_CASTER: (
                "One-third caster",
                "From one-third of your class level",
            ),
        }
        if self.caster_type not in progression:
            return [Paragraph("You gain spell slots for spellcasting.")]
        caster, slots = progression[self.caster_type]
        return [
            Facts(
                (
                    ("Class", self.character_class.value),
                    ("Caster type", caster),
                    ("Spell slots", slots),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        caster_map = {
            CasterType.FULL_CASTER: "You are a full spellcaster and gain spell slots according to the full caster table.",
            CasterType.HALF_CASTER: "You are a half-spellcaster and gain spell slots at half your class level (rounded up).",
            CasterType.WARLOCK_CASTER: "You are a warlock and gain pact magic slots that refresh on short or long rests.",
            CasterType.THIRD_CASTER: "You are a one-third spellcaster and gain spell slots according to one-third of your class level.",
        }
        description = caster_map.get(
            self.caster_type, "You gain spell slots for spellcasting."
        )
        return f"{self.character_class.value} Spellcasting.\n{description}"

    def apply(self, ledger_writer: LedgerWriter):
        # The slots themselves are worked out on read from every registered
        # caster (core.spellcasting_rules.calculate_spell_slots), so it doesn't
        # matter which class's Spell Slots feature applies first.
        ledger_writer.register_caster(self.character_class, self.caster_type)
