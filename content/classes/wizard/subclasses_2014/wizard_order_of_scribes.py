from engine.features.feature import (
    RegainedOn,
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    FeatureTarget,
)
from rules.numbers import MAX_PROFICIENCY_BONUS, levels_gained, proficiency_bonus
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.wizard.wizard import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WizardSubclass2014, CharacterClass
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick


class WizardlyQuill(Feature):
    def __init__(self):
        super().__init__(
            name="Wizardly Quill",
            origin="Order of Scribes Wizard Level 3",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Bonus Action: create a Tiny magic quill in your free hand. It vanishes if you create another or die."
            ),
            Facts(
                (
                    ("Ink", "It needs none; it writes in any color you choose"),
                    (
                        "Copying",
                        "Copying a spell into your spellbook with it takes 2 minutes per spell level",
                    ),
                    (
                        "Erase",
                        "Bonus Action: wave it over text you wrote with it within 5 feet to erase it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a bonus action, you can magically create a Tiny quill in your free hand. The magic quill has the following properties:\n"
            "    * The quill doesn't require ink. When you write with it, it produces ink in a color of your choice on the writing surface.\n"
            "    * The time you must spend to copy a spell into your spellbook equals 2 minutes per spell level if you use the quill for the transcription.\n"
            "    * You can erase anything you write with the quill if you wave the feather over the text as a bonus action, provided the text is within 5 feet of you.\n"
            "\n"
            "This quill disappears if you create another one or if you die."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.OBJECT


class AwakenedSpellbook(Feature):
    def __init__(self):
        super().__init__(
            name="Awakened Spellbook",
            origin="Order of Scribes Wizard Level 3",
            usage_tags=["utility"],
            uses=FeatureUses(
                max_uses=1,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Used by ritual casting at normal speed.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The ritual benefit's once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Your spellbook has an arcane sentience. While you hold it:"),
            Facts(
                (
                    ("Focus", "Use it as a spellcasting focus for your wizard spells"),
                    (
                        "Damage type",
                        "When you cast a wizard spell with a spell slot, swap its damage type for one from another spell in your spellbook of the same level as the slot",
                    ),
                    (
                        "Quick ritual",
                        "Cast a wizard spell as a ritual in its normal casting time instead of +10 minutes; once per Long Rest",
                    ),
                    (
                        "Replace it",
                        "During a Short Rest, with your Wizardly Quill write sigils in a blank book or an attuned magic spellbook; it becomes your spellbook, with all its spells, and the old book's pages go blank",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Using specially prepared inks and ancient incantations passed down by your wizardly order, you have awakened an arcane sentience within your spellbook.\n"
            "\n"
            "While you are holding the book, it grants you the following benefits:\n"
            "    * You can use the book as a spellcasting focus for your wizard spells.\n"
            "    * When you cast a wizard spell with a spell slot, you can temporarily replace its damage type with a type that appears in another spell in your spellbook, which magically alters the spell's formula for this casting only. The latter spell must be of the same level as the spell slot you expend.\n"
            "    * When you cast a wizard spell as a ritual, you can use the spell's normal casting time, rather than adding 10 minutes to it. Once you use this benefit, you can't do so again until you finish a long rest.\n"
            "    * If necessary, you can replace the book over the course of a short rest by using your Wizardly Quill to write arcane sigils in a blank book or a magic spellbook to which you're attuned. At the end of the rest, your spellbook's consciousness is summoned into the new book, which the consciousness transforms into your spellbook, along with all its spells. If the previous book still existed somewhere, all the spells vanish from its pages."
        )
        return description


class ManifestMind(Feature):
    def __init__(self):
        super().__init__(
            name="Manifest Mind",
            origin="Order of Scribes Wizard Level 6",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration="Until Dismissed Or >300 Feet",
                range="60 Feet",
            ),
            usage_tags=["utility"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=levels_gained(proficiency_bonus, from_level=6),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses of casting from the mind are in the panel below.
        return [
            Paragraph(
                "Conjure the mind of your Awakened Spellbook as a Tiny spectral object. It's intangible and doesn't occupy its space."
            ),
            Facts(
                (
                    ("Action", "Bonus Action, while the book is on your person"),
                    ("Range", "An unoccupied space within 60 feet"),
                    (
                        "Senses",
                        "It sees and hears, has Darkvision 60 feet, sheds Dim Light in a 10-foot radius, and shares what it senses with you telepathically",
                    ),
                    (
                        "Move it",
                        "Bonus Action: up to 30 feet to an unoccupied space you or it can see; it passes through creatures, not objects",
                    ),
                    (
                        "Ends",
                        "It's more than 300 feet from you, Dispel Magic targets it, the book is destroyed, you die, or you dismiss it (Bonus Action)",
                    ),
                    (
                        "Conjure again",
                        "Once per Long Rest, or expend a spell slot of any level",
                    ),
                )
            ),
            Option(
                "Cast from the mind",
                (
                    Facts(
                        (
                            (
                                "Effect",
                                "When you cast a wizard spell on your turn, cast it as if from the mind's space, using its senses",
                            ),
                            ("Uses", "Proficiency Bonus per Long Rest"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can conjure forth the mind of your Awakened Spellbook. As a bonus action while the book is on your person, you can cause the mind to manifest as a Tiny spectral object, hovering in an unoccupied space of your choice within 60 feet of you. The spectral mind is intangible and doesn't occupy its space, and it sheds dim light in a 10-foot radius. It looks like a ghostly tome, a cascade of text, or a scholar from the past (your choice).\n"
            "\n"
            "While manifested, the spectral mind can hear and see, and it has darkvision with a range of 60 feet. The mind can telepathically share with you what it sees and hears (no action required).\n"
            "\n"
            "Whenever you cast a wizard spell on your turn, you can cast it as if you were in the spectral mind's space, instead of your own, using its senses. You can do so a number of times per day equal to your proficiency bonus, and you regain all expended uses when you finish a long rest.\n"
            "\n"
            "As a bonus action, you can cause the spectral mind to hover up to 30 feet to an unoccupied space that you or it can see. It can pass through creatures but not objects.\n"
            "\n"
            "The spectral mind stops manifesting if it is ever more than 300 feet away from you, if someone casts Dispel Magic on it, if the Awakened Spellbook is destroyed, if you die, or if you dismiss the spectral mind as a bonus action.\n"
            "\n"
            "Once you conjure the mind, you can't do so again until you finish a long rest, unless you expend a spell slot of any level to conjure it again."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class MasterScriviner(Feature):
    def __init__(self):
        super().__init__(
            name="Master Scriviner",
            origin="Order of Scribes Wizard Level 10",
            usage_tags=["utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Spell scrolls",
                        "Crafting spell scrolls (Dungeon Master's Guide) with your Wizardly Quill takes half the gold and time",
                    ),
                )
            ),
            Option(
                "Enhanced scroll",
                (
                    Facts(
                        (
                            (
                                "When",
                                "Whenever you finish a long rest, touch your Wizardly Quill to blank paper or parchment, with your Awakened Spellbook within 5 feet",
                            ),
                            (
                                "Spell",
                                "A 1st- or 2nd-level spell from the book with a casting time of 1 action. On the scroll it counts as one level higher.",
                            ),
                            (
                                "Casting",
                                "Read it as an action. Only you can understand it.",
                            ),
                            (
                                "Lasts",
                                "Until you cast it or finish your next long rest",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Whenever you finish a long rest, you can create one magic scroll by touching your Wizardly Quill to a blank piece of paper or parchment and causing one spell from your Awakened Spellbook to be copied onto the scroll. The spellbook must be within 5 feet of you when you make the scroll.\n"
            "\n"
            "The chosen spell must be of 1st or 2nd level and must have a casting time of 1 action. Once in the scroll, the spell's power is enhanced, counting as one level higher than normal. You can cast the spell from the scroll by reading it as an action. The scroll is unintelligible to anyone else, and the spell vanishes from the scroll when you cast it or when you finish your next long rest.\n"
            "\n"
            "You are also adept at crafting spell scrolls, which are described in the treasure chapter of the Dungeon Master's Guide. The gold and time you must spend to make such a scroll are halved if you use your Wizardly Quill."
        )
        return description


class OneWithTheWord(Feature):
    def __init__(self):
        super().__init__(
            name="One with the Word",
            origin="Order of Scribes Wizard Level 14",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, duration="1d6 Long Rests"
            ),
            usage_tags=["buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Your soul is entwined with your Awakened Spellbook."),
            Facts(
                (
                    (
                        "Lore",
                        "While the book is on your person, Advantage on Intelligence (Arcana) checks",
                    ),
                )
            ),
            Option(
                "Sacrifice the mind",
                (
                    Facts(
                        (
                            ("Action", "Reaction"),
                            (
                                "Trigger",
                                "You take damage while the spectral mind is manifested",
                            ),
                            (
                                "Effect",
                                "Dismiss the mind to prevent all of that damage",
                            ),
                            (
                                "Cost",
                                "Roll 3d6: spells of your choice with a combined level of at least the roll vanish from the book (not enough spells: you drop to 0 Hit Points). You can't cast them, even from a scroll or another spellbook, until you finish 1d6 Long Rests; then they return.",
                            ),
                            ("Limit", "Once per Long Rest"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your connection to your Awakened Spellbook has become so profound that your soul has become entwined with it. While the book is on your person, you have advantage on all Intelligence (Arcana) checks, as the spellbook helps you remember magical lore.\n"
            "\n"
            "Moreover, if you take damage while your spellbook's mind is manifested, you can prevent all of that damage to you by using your reaction to dismiss the spectral mind, using its magic to save yourself. Then roll 3d6. The spellbook temporarily loses spells of your choice that have a combined spell level equal to that roll or higher. For example, if the roll's total is 9, spells vanish from the book that have a combined level of at least 9, which could mean one 9th-level spell, three 3rd-level spells, or some other combination. If there aren't enough spells in the book to cover this cost, you drop to 0 hit points.\n"
            "\n"
            "Until you finish 1d6 long rests, you are incapable of casting the lost spells, even if you find them on a scroll or in another spellbook. After you finish the required number of rests, the spells reappear in the spellbook.\n"
            "\n"
            "Once you use this reaction, you can't do so again until you finish a long rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class WizardOrderOfScribesLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WizardlyQuill())
        data.add_feature(AwakenedSpellbook())


@attr.dataclass
class WizardOrderOfScribesLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ManifestMind(),
            extends=AwakenedSpellbook,
        )


@attr.dataclass
class WizardOrderOfScribesLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            MasterScriviner(),
            extends=AwakenedSpellbook,
        )


@attr.dataclass
class WizardOrderOfScribesLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            OneWithTheWord(),
            extends=AwakenedSpellbook,
        )


class WizardOrderOfScribesCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass2014.ORDER_OF_SCRIBES.value,
            skills=skills,
        )


class WizardOrderOfScribesMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass2014.ORDER_OF_SCRIBES.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WizardSubclass2014.ORDER_OF_SCRIBES,
    character_class=CharacterClass.WIZARD,
    args_class=WizardOrderOfScribesCustomStarterClassArgs,
    levels={
        3: WizardOrderOfScribesLevel3,
        6: WizardOrderOfScribesLevel6,
        10: WizardOrderOfScribesLevel10,
        14: WizardOrderOfScribesLevel14,
    },
)
