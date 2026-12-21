from rules.abilities import Ability
from rules.conditions import Condition
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
)
from engine.features.improvements import ConditionImmunity
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import MAX_ABILITY_MODIFIER
from combat_effects.combat_effect import CombatEffect
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.warlock.warlock import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass, CharacterClass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class ArchfeySpells(Feature):
    def __init__(self):
        super().__init__(name="Archfey Spells", origin="Archfey Patron Warlock Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Warlock level shown, you always have these spells prepared."
            ),
            Table(
                ("Warlock level", "Spells"),
                (
                    (
                        "3",
                        "Calm Emotions, Faerie Fire, Misty Step, Phantasmal Force, Sleep",
                    ),
                    ("5", "Blink, Plant Growth"),
                    ("7", "Dominate Beast, Greater Invisibility"),
                    ("9", "Dominate Person, Seeming"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The magic of your patron ensures you always have certain spells ready; when you reach a Warlock level specified in the Archfey Spells table, you thereafter always have the listed spells prepared."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its spells are in the picker as spells.
        return []


class StepsOfTheFey(Feature):
    def __init__(self):
        super().__init__(
            name="Steps of the Fey",
            origin="Archfey Patron Warlock Level 3",
            usage_tags=["heal", "control"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Charisma modifier.",
            ),
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.CHARISMA)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_charisma_modifier())

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Free Misty Step uses are in the panel below.
        return [
            Paragraph(
                "Cast Misty Step without a spell slot, Charisma modifier (minimum once) times per Long Rest."
            ),
            Option(
                "Extra effect (choose one per casting)",
                (
                    Facts(
                        (
                            (
                                "Refreshing Step",
                                "Right after you teleport, you or a creature you can see within 10 feet gains 1d10 Temporary Hit Points",
                            ),
                            (
                                "Taunting Step",
                                f"Creatures within 5 feet of the space you left make a Wisdom save against your spell save DC ({dc_formula(Ability.CHARISMA)}) or have Disadvantage on attack rolls against creatures other than you until the start of your next turn",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your patron grants you the ability to move between the boundaries of the planes. You can cast Misty Step without expending a spell slot a number of times equal to your Charisma modifier (minimum of once), and you regain all expended uses when you finish a Long Rest.\n"
            "In addition, whenever you cast that spell, you can choose one of the following additional effects.\n"
            "    * Refreshing Step: Immediately after you teleport, you or one creature you can see within 10 feet of yourself gains 1d10 Temporary Hit Points.\n"
            "    * Taunting Step: Creatures within 5 feet of the space you left must succeed on a Wisdom saving throw against your spell save DC or have Disadvantage on attack rolls against creatures other than you until the start of your next turn."
        )
        return description


class MistyEscape(Feature):
    def __init__(self):
        super().__init__(
            name="Misty Escape",
            origin="Archfey Patron Warlock Level 6",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["buff", "damage"],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.CHARISMA)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Escape in a burst of fey magic."),
            Facts(
                (("Reaction", "Cast Misty Step as a Reaction when you take damage"),)
            ),
            Option(
                "New Steps of the Fey options",
                (
                    Facts(
                        (
                            (
                                "Disappearing Step",
                                "You're Invisible until the start of your next turn, or until right after you attack, deal damage or cast a spell",
                            ),
                            (
                                "Dreadful Step",
                                f"Creatures within 5 feet of the space you left or arrive in (your choice) make a Wisdom save against your spell save DC ({dc_formula(Ability.CHARISMA)}) or take 2d10 Psychic damage",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can cast Misty Step as a Reaction in response to taking damage.\n"
            "In addition, the following effects are now among your Steps of the Fey options.\n"
            "Disappearing Step. You have the Invisible condition until the start of your next turn or until immediately after you make an attack roll, deal damage, or cast a spell.\n"
            "Dreadful Step. Creatures within 5 feet of the space you left or the space you appear in (your choice) must succeed on a Wisdom saving throw against your spell save DC or take 2d10 Psychic damage."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class BeguilingDefenses(Feature):
    def __init__(self):
        super().__init__(
            name="Beguiling Defenses",
            origin="Archfey Patron Warlock Level 10",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["buff", "damage"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )
        self._immunity = ConditionImmunity(Condition.CHARMED)

    def apply(self, ledger_writer: LedgerWriter):
        self._immunity.apply(ledger_writer)

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.CHARISMA)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph(
                "Your patron guards your mind and body. You're immune to the Charmed condition."
            ),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "Right after a creature you can see hits you with an attack roll",
                    ),
                    ("Effect", "Halve the damage you take (round down)"),
                    (
                        "Save",
                        f"The attacker makes a Wisdom save against your spell save DC ({dc_formula(Ability.CHARISMA)})",
                    ),
                    ("Failed", "It takes Psychic damage equal to the damage you take"),
                    (
                        "Recharge",
                        "Once per Long Rest, or expend a Pact Magic spell slot (no action required) to restore it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your patron teaches you how to guard your mind and body. You are immune to the Charmed condition.\n"
            "In addition, immediately after a creature you can see hits you with an attack roll, you can take a Reaction to reduce the damage you take by half (round down), and you can force the attacker to make a Wisdom saving throw against your spell save DC. On a failed save, the attacker takes Psychic damage equal to the damage you take. Once you use this Reaction, you can't use it again until you finish a Long Rest unless you expend a Pact Magic spell slot (no action required) to restore your use of it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class BewitchingMagic(Feature):
    def __init__(self):
        super().__init__(
            name="Bewitching Magic", origin="Archfey Patron Warlock Level 14"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "Immediately after you cast an Enchantment or Illusion spell using an action and a spell slot",
                    ),
                    (
                        "Effect",
                        "Cast Misty Step as part of the same action, without expending a spell slot",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your patron grants you the ability to weave your magic with teleportation. Immediately after you cast an Enchantment or Illusion spell using an action and a spell slot, you can cast Misty Step as part of the same action and without expending a spell slot."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class WarlockArchfeyLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArchfeySpells())
        data.add_feature(StepsOfTheFey())
        data.add_spell(Spells.FaerieFire)
        data.add_spell(Spells.CalmEmotions)
        data.add_spell(Spells.MistyStep)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.Sleep)


@attr.dataclass
class WarlockArchfeyLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blink)
        data.add_spell(Spells.PlantGrowth)


@attr.dataclass
class WarlockArchfeyLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            MistyEscape(),
            extends=StepsOfTheFey,
        )


@attr.dataclass
class WarlockArchfeyLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominateBeast)
        data.add_spell(Spells.GreaterInvisibility)


@attr.dataclass
class WarlockArchfeyLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DominatePerson)
        data.add_spell(Spells.Seeming)


@attr.dataclass
class WarlockArchfeyLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BeguilingDefenses())


@attr.dataclass
class WarlockArchfeyLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BewitchingMagic())


class WarlockArchfeyCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_ARCHFEY.value,
            skills=skills,
        )


class WarlockArchfeyMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_ARCHFEY.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WarlockSubclass.THE_ARCHFEY,
    character_class=CharacterClass.WARLOCK,
    args_class=WarlockArchfeyCustomStarterClassArgs,
    levels={
        3: WarlockArchfeyLevel3,
        5: WarlockArchfeyLevel5,
        6: WarlockArchfeyLevel6,
        7: WarlockArchfeyLevel7,
        9: WarlockArchfeyLevel9,
        10: WarlockArchfeyLevel10,
        14: WarlockArchfeyLevel14,
    },
)
