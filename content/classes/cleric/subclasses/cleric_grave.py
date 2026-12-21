from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    RegainedOn,
)
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.cleric.cleric import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.cleric import cleric_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class GraveDomainSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Grave Domain Spells", origin="Grave Domain Cleric Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Cleric level shown, you always have these spells prepared."
            ),
            Table(
                ("Cleric level", "Spells"),
                (
                    (
                        "3",
                        "Detect Evil and Good, False Life, Gentle Repose, Ray of Enfeeblement, Spare the Dying",
                    ),
                    ("5", "Revivify, Vampiric Touch"),
                    ("7", "Blight, Death Ward"),
                    ("9", "Dispel Evil and Good, Raise Dead"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your connection to this divine domain ensures you always have certain spells ready. When you reach a Cleric level specified in the Grave Domain Spells table, you thereafter always have the listed spells prepared.\n"
            "Grave Domain Spells\n"
            "Cleric Level	Spells\n"
            "3	Detect Evil and Good, False Life, Gentle Repose, Ray of Enfeeblement, Spare the Dying\n"
            "5	Revivify, Vampiric Touch\n"
            "7	Blight, Death Ward\n"
            "9	Dispel Evil and Good, Raise Dead"
        )
        return description


class CircleOfMortality(Feature):
    def __init__(self):
        super().__init__(
            name="Circle of Mortality",
            origin="Grave Domain Cleric Level 3",
            usage_tags=["damage", "heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Pull of Death",
                        "Once per turn, when you damage a creature that's missing any Hit Points with a spell or an attack roll, it takes +1d4 Necrotic damage (1d6 from Cleric level 11)",
                    ),
                    ("Return to Life", "Cast Spare the Dying as a Bonus Action"),
                    (
                        "Healing the fallen",
                        "When you heal a creature at 0 Hit Points with a spell or Channel Divinity, use the maximum on each healing die instead of rolling",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can manipulate the balance between life and death, granting you the following benefits.\n"
            "Pull of Death. Once per turn, when you deal damage to a creature that's missing any Hit Points by casting a spell or by hitting with an attack roll, that creature takes an extra 1d4 Necrotic damage. This extra damage increases to 1d6 when you reach Cleric level 11.\n"
            "Return to Life. You can cast Spare the Dying as a Bonus Action.\n"
            "Additionally, when you would normally roll one or more dice to restore Hit Points to a creature at 0 Hit Points with a spell or Channel Divinity, don't roll those dice for the healing; instead, use the highest number possible for each die. For example, instead of restoring 2d4 Hit Points to a creature at 0 Hit Points with a spell, you restore 8."
        )
        return description


class PathToTheGrave(Feature):
    def __init__(self):
        super().__init__(
            name="Path to the Grave",
            origin="Grave Domain Cleric Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration="Until Start of Your Next Turn",
                range="30 Feet",
            ),
            usage_tags=["control", "damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action, presenting your Holy Symbol"),
                    ("Cost", "One use of Channel Divinity"),
                    ("Range", "30 feet"),
                    ("Target", "One creature you can see"),
                    (
                        "Curse",
                        "Until the start of your next turn, Disadvantage on attack rolls and saving throws",
                    ),
                    (
                        "End it",
                        "When you or an ally you can see hits it with an attack roll, end the curse (no action required): the attack deals extra Necrotic or Radiant damage equal to your Cleric level",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you present your Holy Symbol and expend a use of Channel Divinity to curse one creature you can see within 30 feet of yourself until the start of your next turn. While cursed, the creature has Disadvantage on attack rolls and saving throws.\n"
            "When you or an ally you can see hits the cursed target with an attack roll, you can end the curse early (no action required) to make the attack deal extra Necrotic or Radiant damage (your choice) equal to your Cleric level."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class SentinelAtDeathsDoor(Feature):
    def __init__(self):
        super().__init__(
            name="Sentinel at Death's Door",
            origin="Grave Domain Cleric Level 6",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="60 Feet"
            ),
            usage_tags=["buff"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Wisdom modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Wisdom modifier, minimum of once) are in the panel below.
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "You or a Bloodied creature you can see within 60 feet is hit with an attack roll",
                    ),
                    ("Effect", "Halve the attack's damage (round down)"),
                    (
                        "Critical Hit",
                        "Any effects triggered by the Critical Hit are canceled",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you or a Bloodied creature you can see within 60 feet of yourself is hit with an attack roll, you can take a Reaction to halve that attack's damage (round down). If the triggering attack roll was a Critical Hit, any effects triggered by a Critical Hit are canceled.\n"
            "You can use this feature a number of times equal to your Wisdom modifier (minimum of once). You regain all expended uses when you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_wisdom_modifier())

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class DivineReaper(Feature):
    def __init__(self):
        super().__init__(
            name="Divine Reaper",
            origin="Grave Domain Cleric Level 17",
            activation=FeatureActivation(range="60 Feet"),
            usage_tags=["heal"],
            uses=FeatureUses(
                max_uses=1,
                regain_all=RegainedOn.SHORT_OR_LONG_REST,
                current_formula="Used by Keeper of Souls.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Keeper of Souls' once-per-rest box is in the panel below.
        return [
            Facts(
                (
                    (
                        "Enhanced Necromancy",
                        "When you cast a Necromancy spell of level 5 or lower that targets one creature, or a Grave Domain spell, expend a Channel Divinity use to target a second creature in range (providing costly or consumed Material components for each)",
                    ),
                    (
                        "Keeper of Souls",
                        "When an enemy dies within 60 feet of you, you or a creature you can see within 60 feet regains 2 x Cleric level Hit Points. Not while you're Incapacitated. Once per Short or Long Rest; expend a level 6+ spell slot (no action required) to use it again.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your deep connection to this domain renders you a hallowed harbinger of death, granting you the following benefits.\n"
            "Enhanced Necromancy. When you cast a spell of level 5 or lower from the Necromancy school that targets one creature, or when you cast a spell from the Grave Domain Spells table, you can expend a use of Channel Divinity to target a second creature within the spell's range. If the spell requires costly or consumed Material components, you must provide Material components for each target.\n"
            "Keeper of Souls. When an enemy dies within 60 feet of you, you or one creature you can see within 60 feet of yourself regains Hit Points equal to twice your Cleric level. You can't use this feature if you have the Incapacitated condition. Once you use this feature, you can't use it again until you finish a Short or Long Rest, unless you expend a level 6+ spell slot (no action required) to restore your use of it."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST


@attr.dataclass
class ClericGraveLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DetectEvilAndGood)
        data.add_spell(Spells.FalseLife)
        data.add_spell(Spells.GentleRepose)
        data.add_spell(Spells.RayOfEnfeeblement)
        data.add_spell(Spells.SpareTheDying)
        data.add_feature(
            PathToTheGrave(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(CircleOfMortality())


@attr.dataclass
class ClericGraveLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Revivify)
        data.add_spell(Spells.VampiricTouch)


@attr.dataclass
class ClericGraveLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SentinelAtDeathsDoor())


@attr.dataclass
class ClericGraveLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Blight)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class ClericGraveLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DispelEvilAndGood)
        data.add_spell(Spells.RaiseDead)


@attr.dataclass
class ClericGraveLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DivineReaper())


class ClericGraveCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.GRAVE.value,
            skills=skills,
        )


class ClericGraveMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.GRAVE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ClericSubclass.GRAVE,
    character_class=CharacterClass.CLERIC,
    args_class=ClericGraveCustomStarterClassArgs,
    levels={
        3: ClericGraveLevel3,
        5: ClericGraveLevel5,
        6: ClericGraveLevel6,
        7: ClericGraveLevel7,
        9: ClericGraveLevel9,
        17: ClericGraveLevel17,
    },
)
