from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTrigger,
    FeatureUses,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
)
from engine.features.feature_text import (
    compress_level_progression,
    Block,
    Facts,
    Paragraph,
)
from engine.character.view import CharacterView


class ReplacingEldritchInvocations(Feature):
    def __init__(self):
        super().__init__(
            name="Replacing Eldritch Invocations",
            origin="Warlock Level 1",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The number known at each level is in the panel below.
        return [
            Facts(
                (
                    (
                        "Replacing",
                        "Whenever you gain a Warlock level, replace one invocation with another you qualify for. You can't replace one that's a prerequisite for another invocation you have.",
                    ),
                    (
                        "Gaining",
                        "Learn more at certain Warlock levels (see Scaling below)",
                    ),
                    (
                        "Duplicates",
                        "You can't take the same invocation twice unless its description says otherwise",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Replacing and Gaining Invocations. Whenever you gain a Warlock level, you can replace one of your invocations with another one for which you qualify. You can't replace an invocation if it's a prerequisite for another invocation that you have.\n"
            "When you gain certain Warlock levels, you gain more invocations of your choice, as shown in the Invocations column of the Warlock Features table.\n"
            "You can't pick the same invocation more than once unless its description says otherwise."
        )
        return description

    def get_resource_tiles(
        self, character: CharacterView
    ) -> list[tuple[str, list[tuple[str, str]]]]:
        invocations_known_by_level = {
            1: 1,
            2: 3,
            3: 3,
            4: 3,
            5: 5,
            6: 5,
            7: 6,
            8: 6,
            9: 7,
            10: 7,
            11: 7,
            12: 8,
            13: 8,
            14: 8,
            15: 9,
            16: 9,
            17: 9,
            18: 10,
            19: 10,
            20: 10,
        }
        steps = [
            (f"Lv {level_range}", str(value))
            for level_range, value in compress_level_progression(
                invocations_known_by_level
            )
        ]
        return [("Eldritch Invocations Known", steps)]


class ReplacingCantripsAndSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Replacing Cantrips and Spells",
            origin="Warlock Level 1",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Whenever you gain a Warlock level, you can replace:"),
            Facts(
                (
                    ("A cantrip", "With another Warlock cantrip of your choice"),
                    ("A spell", "With another Warlock spell of an eligible level"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Whenever you gain a Warlock level, you can replace one of your cantrips from this feature with another Warlock cantrip of your choice.\n"
            "Whenever you gain a Warlock level, you can replace one spell on your list with another Warlock spell of an eligible level."
        )
        return description


class RegainingSpellSlots(Feature):
    def __init__(self):
        super().__init__(
            name="Regaining Spell Slots",
            origin="Warlock Level 1",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Short or Long Rest",
                        "Regain all expended Pact Magic spell slots",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You regain all expended Pact Magic spell slots when you finish a Short or Long Rest."
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST


class MagicalCunning(Feature):
    def __init__(self):
        super().__init__(
            name="Magical Cunning",
            origin="Warlock Level 2",
            activation=FeatureActivation(
                action_type=ActionType.NO_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
            ),
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Facts(
                (
                    ("Time", "1 minute, performing an esoteric rite"),
                    (
                        "Effect",
                        "At the end of it, regain expended Pact Magic spell slots, up to half your maximum (round up)",
                    ),
                    (
                        "From Warlock level 20",
                        "Regain all your expended Pact Magic spell slots instead (Eldritch Master)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can perform an esoteric rite for 1 minute. At the end of it, you regain expended Pact Magic spell slots but no more than a number equal to half your maximum (round up). Once you use this feature, you can't do so again until you finish a Long Rest."
        return description


class ContactPatron(Feature):
    def __init__(self):
        super().__init__(name="Contact Patron", origin="Warlock Level 9")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Communicate with your patron directly."),
            Facts(
                (
                    ("Always prepared", "Contact Other Plane"),
                    (
                        "Free casting",
                        "Cast it without a spell slot to contact your patron, and automatically succeed on its saving throw",
                    ),
                    ("Limit", "Once per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "In the past, you usually contacted your patron through intermediaries. Now you can communicate directly; you always have the Contact Other Plane spell prepared. With this feature, you can cast the spell without expending a spell slot to contact your patron, and you automatically succeed on the spell's saving throw.\n"
            "Once you cast the spell with this feature, you can't do so in this way again until you finish a Long Rest."
        )
        return description


class MysticArcanum(Feature):
    def __init__(self):
        super().__init__(name="Mystic Arcanum", origin="Warlock Level 11")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Your patron grants you magical secrets: high-level Warlock spells you cast without a slot."
            ),
            Facts(
                (
                    (
                        "Arcana",
                        "One Warlock spell of each level: level 6 now, level 7 at Warlock level 13, level 8 at 15, level 9 at 17",
                    ),
                    (
                        "Casting",
                        "Cast each arcanum once without expending a spell slot; regain all when you finish a Long Rest",
                    ),
                    (
                        "Swap",
                        "Whenever you gain a Warlock level, replace one arcanum with another Warlock spell of the same level",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your patron grants you a magical secret called an arcanum. Choose one level 6 Warlock spell as this arcanum.\n"
            "You can cast your arcanum spell once without expending a spell slot, and you must finish a Long Rest before you can cast it in this way again.\n"
            "As shown in the Warlock Features table, you gain another Warlock spell of your choice that can be cast in this way when you reach Warlock levels 13 (level 7 spell), 15 (level 8 spell), and 17 (level 9 spell). You regain all uses of your Mystic Arcanum when you finish a Long Rest.\n"
            "Whenever you gain a Warlock level, you can replace one of your arcanum spells with another Warlock spell of the same level."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST


class EldritchMaster(Feature):
    def __init__(self):
        super().__init__(name="Eldritch Master", origin="Warlock Level 20")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Magical Cunning",
                        "Regain all your expended Pact Magic spell slots when you use it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you use your Magical Cunning feature, you regain all your expended Pact Magic spell slots."
        return description
