from rules.damage import DamageType
from rules.abilities import Ability
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import DamageResistance
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import MAX_ABILITY_MODIFIER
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
from content.classes.ranger.ranger import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass, CharacterClass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class FrigidExplorer(Feature):
    def __init__(self):
        super().__init__(
            name="Frigid Explorer",
            origin="Winter Walker Ranger Level 3",
            trigger=FeatureTrigger.ON_HIT,
            usage_tags=["buff", "damage"],
        )
        self._resistance = DamageResistance(DamageType.COLD)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Biting Cold",
                        "Damage from your weapon attacks, Ranger spells and Ranger features ignores Resistance to Cold damage",
                    ),
                    ("Frost Resistance", "Resistance to Cold damage"),
                    (
                        "Polar Strikes",
                        "When you hit a creature with an attack roll using a weapon, deal an extra 1d4 Cold damage (1d6 from Ranger level 11). A target takes it only once per turn.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the following benefits.\n"
            "Biting Cold. Damage from your weapon attacks, Ranger spells, and Ranger features ignores Resistance to Cold damage.\n"
            "Frost Resistance. You have Resistance to Cold damage.\n"
            "Polar Strikes. When you hit a creature with an attack roll using a weapon, you can deal an extra 1d4 Cold damage to the target, which can take this extra damage only once per turn. When you reach Ranger level 11, this extra damage increases to 1d6."
        )
        return description


class HuntersRime(Feature):
    def __init__(self):
        super().__init__(
            name="Hunter's Rime",
            origin="Winter Walker Ranger Level 3",
            trigger=FeatureTrigger.ON_CAST,
            usage_tags=["heal", "control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Ice rimes you and your prey."),
            Facts(
                (
                    (
                        "Casting Hunter's Mark",
                        "Gain 1d10 + Ranger level Temporary Hit Points",
                    ),
                    ("Marked creature", "Can't take the Disengage action"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Ice rimes you and your prey, protecting you and hindering them. When you cast Hunter's Mark, you gain Temporary Hit Points equal to 1d10 plus your Ranger level.\n"
            "Additionally, while a creature is marked by your Hunter's Mark, it can't take the Disengage action."
        )
        return description


class WinterWalkerSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Winter Walker Spells",
            origin="Winter Walker Ranger Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Ranger level shown, you always have these spells prepared."
            ),
            Table(
                ("Ranger level", "Spell"),
                (
                    ("3", "Ice Knife"),
                    ("5", "Hold Person"),
                    ("9", "Remove Curse"),
                    ("13", "Ice Storm"),
                    ("17", "Cone of Cold"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach a Ranger level specified in the Winter Walker Spells table, you thereafter always have the listed spells prepared.\n"
            "Winter Walker Spells\n"
            "Ranger Level	Spells\n"
            "3	Ice Knife\n"
            "5	Hold Person\n"
            "9	Remove Curse\n"
            "13	Ice Storm\n"
            "17	Cone of Cold"
        )
        return description


class FortifyingSoul(Feature):
    def __init__(self):
        super().__init__(
            name="Fortifying Soul",
            origin="Winter Walker Ranger Level 7",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
            ),
            usage_tags=["heal", "buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Facts(
                (
                    ("Action", "Magic action"),
                    (
                        "Target",
                        "Creatures you can see, up to your Wisdom modifier (minimum of one)",
                    ),
                    ("Heal", "1d10 + Ranger level Hit Points each"),
                    (
                        "Courage",
                        "For 1 hour, Advantage on saving throws to avoid or end the Frightened condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your experience surviving harrowing environments allows you to bolster your allies in addition to yourself. As a Magic action, choose a number of creatures you can see equal to your Wisdom modifier (minimum of one). Each chosen creature regains Hit Points equal to 1d10 plus your Ranger level and has Advantage on saving throws to avoid or end the Frightened condition for 1 hour.\n"
            "Once you use this feature, you can't use it again until you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class ChillingRetribution(Feature):
    def __init__(self):
        super().__init__(
            name="Chilling Retribution",
            origin="Winter Walker Ranger Level 11",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, duration="Until End of Your Next Turn"
            ),
            usage_tags=["control"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Wisdom modifier.",
            ),
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.WISDOM)

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_wisdom_modifier())

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Wisdom modifier, minimum of once) are in the panel below.
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "A creature hits you with an attack roll"),
                    (
                        "Save",
                        f"Wisdom save against your spell save DC ({dc_formula(Ability.WISDOM)})",
                    ),
                    (
                        "Failed",
                        "Stunned until the end of your next turn; its Speed is 0 while Stunned",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When a creature hits you with an attack roll, you can take a Reaction to force the creature to make a Wisdom saving throw against your spell save DC. On a failed save, the target has the Stunned condition until the end of your next turn. While the target is Stunned, its Speed is reduced to 0 feet.\n"
            "You can use this feature a number of times equal to your Wisdom modifier (minimum of once), and you regain all expended uses when you finish a Long Rest."
        )
        return description


class FrozenHaunt(Feature):
    def __init__(self):
        super().__init__(
            name="Frozen Haunt",
            origin="Winter Walker Ranger Level 15",
            activation=FeatureActivation(range="15 Feet", range_shape="Emanation"),
            usage_tags=["damage", "buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph(
                "When you cast Hunter's Mark, you can take on a ghostly, snowy form until the spell ends."
            ),
            Facts(
                (
                    (
                        "Limit",
                        "Once per Long Rest; expend a level 4+ spell slot (no action required) to use it again",
                    ),
                )
            ),
            Option(
                "While in the form",
                (
                    Facts(
                        (
                            (
                                "Frozen Soul",
                                "Immunity to Cold damage. When you take the form and at the start of each of your turns, creatures of your choice in a 15-foot Emanation take 2d4 Cold damage.",
                            ),
                            (
                                "Partially Incorporeal",
                                "Immunity to Grappled, Prone and Restrained. Move through creatures and objects as Difficult Terrain; take 1d10 Force damage if you end your turn inside one. If the form ends while you're inside one, you're shunted to the nearest unoccupied space.",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you cast Hunter's Mark, you can adopt a ghostly, snowy form. This form lasts until the spell ends, and while you are in this form, you gain the following benefits. Once you use this feature, you can't use it again until you finish a Long Rest unless you expend a level 4+ spell slot (no action required).\n"
            "Frozen Soul. You have Immunity to Cold damage. When you first adopt this form and at the start of each of your subsequent turns, each creature of your choice in a 15-foot Emanation originating from you takes 2d4 Cold damage.\n"
            "Partially Incorporeal. You have Immunity to the Grappled, Prone, and Restrained conditions. You can move through creatures and objects as if they were Difficult Terrain, but you take 1d10 Force damage if you end your turn inside a creature or an object. If the form ends while you are inside a creature or an object, you are shunted to the nearest unoccupied space."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


@attr.dataclass
class RangerWinterWalkerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FrigidExplorer())
        data.add_feature(WinterWalkerSpells())
        data.add_feature(HuntersRime())
        data.add_spell(Spells.IceKnife)


@attr.dataclass
class RangerWinterWalkerLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HoldPerson)


@attr.dataclass
class RangerWinterWalkerLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FortifyingSoul())


@attr.dataclass
class RangerWinterWalkerLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.RemoveCurse)


@attr.dataclass
class RangerWinterWalkerLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ChillingRetribution())


@attr.dataclass
class RangerWinterWalkerLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.IceStorm)


@attr.dataclass
class RangerWinterWalkerLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FrozenHaunt())


@attr.dataclass
class RangerWinterWalkerLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConeOfCold)


class RangerWinterWalkerCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.WINTER_WALKER.value,
            skills=skills,
        )


class RangerWinterWalkerMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.WINTER_WALKER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RangerSubclass.WINTER_WALKER,
    character_class=CharacterClass.RANGER,
    args_class=RangerWinterWalkerCustomStarterClassArgs,
    levels={
        3: RangerWinterWalkerLevel3,
        5: RangerWinterWalkerLevel5,
        7: RangerWinterWalkerLevel7,
        9: RangerWinterWalkerLevel9,
        11: RangerWinterWalkerLevel11,
        13: RangerWinterWalkerLevel13,
        15: RangerWinterWalkerLevel15,
        17: RangerWinterWalkerLevel17,
    },
)
