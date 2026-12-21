from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from rules.numbers import MAX_PROFICIENCY_BONUS, levels_gained, proficiency_bonus
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from rules.dice import Die, Dice
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.cleric.cleric import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass2014, CharacterClass
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick


class PeaceDomainSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Peace Domain Spells", origin="Peace Domain Cleric Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Cleric level shown, you always have these spells prepared."
            ),
            Table(
                ("Cleric level", "Spells"),
                (
                    ("1", "Heroism, Sanctuary"),
                    ("3", "Aid, Warding Bond"),
                    ("5", "Beacon of Hope, Sending"),
                    ("7", "Aura of Purity, Otiluke's Resilient Sphere"),
                    ("9", "Greater Restoration, Rary's Telepathic Bond"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your connection to this divine domain ensures you always have certain spells ready. When you reach a Cleric level specified in the Peace Domain Spells table, you thereafter always have the listed spells prepared.\n"
            "Peace Domain Spells\n"
            "Cleric Level\tSpells\n"
            "1st\tHeroism, Sanctuary\n"
            "3rd\tAid, Warding Bond\n"
            "5th\tBeacon of Hope, Sending\n"
            "7th\tAura of Purity, Otiluke's Resilient Sphere\n"
            "9th\tGreater Restoration, Rary's Telepathic Bond"
        )
        return description


class ImplementOfPeace(Feature):
    def __init__(self):
        super().__init__(
            name="Implement of Peace", origin="Peace Domain Cleric Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Skill proficiency",
                        "Insight, Performance or Persuasion (your choice)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain proficiency in the Insight, Performance, or Persuasion skill (your choice)."
        return description


class EmboldeningBond(Feature):
    def __init__(self):
        super().__init__(
            name="Emboldening Bond",
            origin="Peace Domain Cleric Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(
                    10, TimeUnit.MINUTE, or_until="Until You Use This Feature Again"
                ),
                range="30 Feet",
            ),
            usage_tags=["buff"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=levels_gained(proficiency_bonus, from_level=3),
            ),
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Paragraph("Bond creatures at peace with one another."),
            Facts(
                (
                    ("Action", "Action"),
                    ("Range", "30 feet"),
                    (
                        "Target",
                        "Up to Proficiency Bonus willing creatures (can include you)",
                    ),
                    ("Duration", "10 minutes, or until you use this feature again"),
                    (
                        "Bond",
                        "While within 30 feet of another bonded creature, a bonded creature can add a d4 to an attack roll, ability check or saving throw, once per turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can forge an empowering bond among people who are at peace with one another. As an action, you choose a number of willing creatures within 30 feet of you (this can include yourself) equal to your proficiency bonus. You create a magical bond among them for 10 minutes or until you use this feature again. While any bonded creature is within 30 feet of another, the creature can roll a d4 and add the number rolled to an attack roll, an ability check, or a saving throw it makes. Each creature can add the d4 no more than once per turn.\n"
            "You can use this feature a number of times equal to your proficiency bonus, and you regain all expended uses when you finish a long rest."
        )
        return description

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class BalmOfPeaceChannelDivinity(Feature):
    def __init__(self):
        super().__init__(
            name="Channel Divinity: Balm of Peace",
            origin="Peace Domain Cleric Level 3",
            usage_tags=["heal"],
            activation=FeatureActivation(action_type="action"),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Cost", "One use of Channel Divinity"),
                    (
                        "Action",
                        "Action: move up to your speed without provoking opportunity attacks",
                    ),
                    (
                        "Heal",
                        "Each other creature you move within 5 feet of regains 2d6 + Wisdom modifier hit points (minimum 1), once per creature per use",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use your Channel Divinity to make your very presence a soothing balm. As an action, you can move up to your speed, without provoking opportunity attacks, and when you move within 5 feet of any other creature during this action, you can restore a number of hit points to that creature equal to 2d6 + your Wisdom modifier (minimum of 1 hit point). A creature can receive this healing only once whenever you take this action."
        description += f"\nRight now: each creature regains {Dice(2, Die.D6) + character.get_wisdom_modifier()} hit points (minimum of 1)."
        return description


class ProtectiveBond(Feature):
    def __init__(self):
        super().__init__(
            name="Protective Bond",
            origin="Peace Domain Cleric Level 6",
            usage_tags=["control"],
            activation=FeatureActivation(action_type="reaction"),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "The bond you forge between people helps them protect each other."
            ),
            Facts(
                (
                    (
                        "Trigger",
                        "A creature affected by your Emboldening Bond is about to take damage",
                    ),
                    (
                        "Who",
                        "A second bonded creature within 30 feet of the first, using its Reaction",
                    ),
                    (
                        "Effect",
                        "It teleports to an unoccupied space within 5 feet of the first creature and takes all the damage instead",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The bond you forge between people helps them protect each other. When a creature affected by your Emboldening Bond feature is about to take damage, a second bonded creature within 30 feet of the first can use its reaction to teleport to an unoccupied space within 5 feet of the first creature. The second creature then takes all the damage instead."
        return description


class ExpansiveBond(Feature):
    def __init__(self):
        super().__init__(
            name="Expansive Bond",
            origin="Peace Domain Cleric Level 17",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Range",
                        "Emboldening Bond and Protective Bond work when the creatures are within 60 feet of each other",
                    ),
                    (
                        "Protective Bond",
                        "The creature taking someone else's damage has Resistance to it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The benefits of your Emboldening Bond and Protective Bond features now work when the creatures are within 60 feet of each other. Moreover, when a creature uses Protective Bond to take someone else's damage, the creature has resistance to that damage."
        return description


@attr.dataclass
class ClericPeaceLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ImplementOfPeace())
        data.add_feature(PeaceDomainSpells())
        data.add_feature(EmboldeningBond())
        data.add_feature(BalmOfPeaceChannelDivinity())


@attr.dataclass
class ClericPeaceLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ProtectiveBond(),
            extends=EmboldeningBond,
        )


@attr.dataclass
class ClericPeaceLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ExpansiveBond(),
            extends=EmboldeningBond,
        )


class ClericPeaceCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass2014.PEACE.value,
            skills=skills,
        )


class ClericPeaceMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass2014.PEACE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ClericSubclass2014.PEACE,
    character_class=CharacterClass.CLERIC,
    args_class=ClericPeaceCustomStarterClassArgs,
    levels={
        3: ClericPeaceLevel3,
        6: ClericPeaceLevel6,
        17: ClericPeaceLevel17,
    },
)
