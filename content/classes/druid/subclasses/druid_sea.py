from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.creatures import CreatureSize
from rules.damage import DamageType
from engine.features.combat_adjustments import PARENT, AddBadgeModifiers, Adjustment
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    CombatPush,
    EffectRoll,
)
from combat_effects.modifiers import EndEvent, EndsWhen, Movement, Resistance
from combat_effects.triggers import CombatTrigger, TriggerAim, TriggerEvent
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from rules.dice import Dice, Die
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.druid.druid import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from engine.character.grants import Grants
from rules.classes import DruidSubclass
from rules.abilities import Skill
from content.classes.druid import druid_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class CircleOfTheSeaSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Circle of the Sea Spells", origin="Circle of the Sea Druid Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Druid level shown, you always have these spells prepared."
            ),
            Table(
                ("Druid level", "Spells"),
                (
                    (
                        "3",
                        "Fog Cloud, Gust of Wind, Ray of Frost, Thunderwave",
                    ),
                    ("5", "Lightning Bolt, Water Breathing"),
                    ("7", "Control Water, Ice Storm"),
                    ("9", "Conjure Elemental, Hold Monster"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you reach a Druid level specified in the Circle of the Sea Spells table, you thereafter always have the listed spells prepared."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It only grants spells, which are in the picker as spells.
        return []


class WrathOfTheSea(Feature):
    def __init__(self):
        super().__init__(
            name="Wrath of the Sea",
            origin="Circle of the Sea Druid Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(
                    10, TimeUnit.MINUTE, or_until="Until Dismissed/Incapacitated"
                ),
                range="5 Feet",
                range_shape="Emanation",
            ),
            usage_tags=["damage", "control"],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.WISDOM)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Surround yourself with a churning aura of ocean spray."),
            Facts(
                (
                    ("Cost", "One use of Wild Shape"),
                    ("Action", "Bonus Action"),
                    ("Area", "5-foot Emanation"),
                    (
                        "Duration",
                        "10 minutes; ends early if you dismiss it (no action required), manifest it again or are Incapacitated",
                    ),
                )
            ),
            Option(
                "Crashing spray",
                (
                    Facts(
                        (
                            (
                                "Action",
                                "When you manifest it, and as a Bonus Action on your later turns",
                            ),
                            ("Target", "Another creature you can see in the Emanation"),
                            (
                                "Save",
                                f"Constitution save against your spell save DC ({dc_formula(Ability.WISDOM)})",
                            ),
                            (
                                "Failed",
                                "Cold damage: a number of d6s equal to your Wisdom modifier (minimum 1d6). A Large or smaller target is pushed up to 15 feet away from you.",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you can expend a use of your Wild Shape to manifest a 5-foot Emanation that takes the form of ocean spray that surrounds you for 10 minutes. It ends early if you dismiss it (no action required), manifest it again, or have the Incapacitated condition.\n"
            "When you manifest the Emanation and as a Bonus Action on your subsequent turns, you can choose another creature you can see in the Emanation. The target must succeed on a Constitution saving throw against your spell save DC or take Cold damage and, if the creature is Large or smaller, be pushed up to 15 feet away from you. To determine this damage, roll a number of d6s equal to your Wisdom modifier (minimum of one die)."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A use of Wild Shape (its parent) and its Bonus Action: the
        # Emanation is a badge on its owner. The spray comes as it's
        # manifested (part of that Bonus Action), then as a Bonus Action on
        # later turns, neither spending another use. Aquatic Affinity (Druid
        # level 6, an extension of this) makes the Emanation 10 feet.
        size = 10 if character.get_class_level(CharacterClass.DRUID) >= 6 else 5
        dice = Dice(max(1, character.get_wisdom_modifier()), Die.D6)
        where = f"another creature you can see in the {size}-foot Emanation."

        def spray(**fields) -> CombatEffect:
            return CombatEffect(
                roll=EffectRoll.SAVE,
                save_ability=Ability.CONSTITUTION,
                damage=(CombatDamage(dice, DamageType.COLD),),
                push=CombatPush(15, up_to=True, largest=CreatureSize.LARGE),
                spends_use=False,
                **fields,
            )

        return [
            CombatEffect(
                conditions=(
                    CombatCondition(
                        "Wrath of the Sea",
                        duration_seconds=10 * 60,
                        modifiers=(EndsWhen((EndEvent.INCAPACITATED,)),),
                    ),
                ),
                targets_self=True,
                notes=(
                    "It ends early if you dismiss it (no action required) or"
                    " manifest it again.",
                ),
            ),
            spray(
                name="Wrath of the Sea: spray",
                action_type=ActionType.NO_ACTION,
                trigger=CombatTrigger(
                    TriggerEvent.USES, after="Wrath of the Sea", aim=TriggerAim.ANOTHER
                ),
                notes=(f"As you manifest it: {where}",),
            ),
            spray(
                name="Wrath of the Sea: spray (later turns)",
                needs_conditions=("Wrath of the Sea",),
                notes=(f"On a later turn of yours: {where}",),
            ),
        ]


class AquaticAffinity(Feature):
    def __init__(self):
        super().__init__(
            name="Aquatic Affinity",
            origin="Circle of the Sea Druid Level 6",
            usage_tags=["buff", "utility"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Wrath of the Sea", "Its Emanation grows to 10 feet"),
                    ("Swim Speed", "Equal to your Speed"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The size of the Emanation created by your Wrath of the Sea increases to 10 feet.\n"
            "In addition, you gain a Swim Speed equal to your Speed."
        )
        return description

    def movement(self, character: CharacterView) -> Movement:
        # "You gain a Swim Speed equal to your Speed." Its 10-foot Emanation
        # is in Wrath of the Sea's rows, from the Druid level.
        return Movement(swims=True)


class Stormborn(Feature):
    def __init__(self):
        super().__init__(
            name="Stormborn",
            origin="Circle of the Sea Druid Level 10",
            usage_tags=["buff", "utility"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("While your Wrath of the Sea is active:"),
            Facts(
                (
                    ("Flight", "A Fly Speed equal to your Speed"),
                    ("Resistance", "Cold, Lightning and Thunder damage"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Wrath of the Sea confers two more benefits while active, as detailed below.\n"
            "Flight. You gain a Fly Speed equal to your Speed.\n"
            "Resistance. You have Resistance to Cold, Lightning, and Thunder damage."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It only changes Wrath of the Sea's badge.
        return []

    def combat_adjustments(self, character: CharacterView) -> tuple[Adjustment, ...]:
        # While Wrath of the Sea (its parent) is on: "a Fly Speed equal to
        # your Speed" and Resistance to Cold, Lightning and Thunder damage.
        return (
            Adjustment(
                PARENT,
                (
                    AddBadgeModifiers(
                        (
                            Movement(flies=True),
                            Resistance(
                                (
                                    DamageType.COLD,
                                    DamageType.LIGHTNING,
                                    DamageType.THUNDER,
                                )
                            ),
                        )
                    ),
                ),
            ),
        )


class OceanicGift(Feature):
    def __init__(self):
        super().__init__(
            name="Oceanic Gift",
            origin="Circle of the Sea Druid Level 14",
            activation=FeatureActivation(range="60 Feet"),
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Gift",
                        "Manifest the Wrath of the Sea Emanation around one willing creature within 60 feet instead of yourself",
                    ),
                    (
                        "Their aura",
                        "They gain all its benefits, using your spell save DC and Wisdom modifier",
                    ),
                    (
                        "Both of you",
                        "Expend two uses of Wild Shape instead of one to manifest it around both of you",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Instead of manifesting the Emanation of Wrath of the Sea around yourself, you can manifest it around one willing creature within 60 feet of yourself. That creature gains all the benefits of the Emanation and uses your spell save DC and Wisdom modifier for it.\n"
            "In addition, you can manifest the Emanation around both the other creature and yourself if you expend two uses of your Wild Shape instead of one when manifesting it."
        )
        return description


@attr.dataclass
class DruidSeaLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(CircleOfTheSeaSpells())
        data.add_feature(WrathOfTheSea(), extends=druid_features.WildShape)
        data.add_spell(Spells.FogCloud, source="Circle of the Sea Spells table")
        data.add_spell(Spells.GustOfWind, source="Circle of the Sea Spells table")
        data.add_spell(Spells.RayOfFrost, source="Circle of the Sea Spells table")
        data.add_spell(Spells.Thunderwave, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.LightningBolt, source="Circle of the Sea Spells table")
        data.add_spell(Spells.WaterBreathing, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            AquaticAffinity(),
            extends=WrathOfTheSea,
        )


@attr.dataclass
class DruidSeaLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ControlWater, source="Circle of the Sea Spells table")
        data.add_spell(Spells.IceStorm, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureElemental, source="Circle of the Sea Spells table")
        data.add_spell(Spells.HoldMonster, source="Circle of the Sea Spells table")


@attr.dataclass
class DruidSeaLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(Stormborn(), extends=WrathOfTheSea)


@attr.dataclass
class DruidSeaLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(OceanicGift(), extends=WrathOfTheSea)


class DruidSeaCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.SEA.value,
            skills=skills,
        )


class DruidSeaMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.SEA.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=DruidSubclass.SEA,
    character_class=CharacterClass.DRUID,
    args_class=DruidSeaCustomStarterClassArgs,
    levels={
        3: DruidSeaLevel3,
        5: DruidSeaLevel5,
        6: DruidSeaLevel6,
        7: DruidSeaLevel7,
        9: DruidSeaLevel9,
        10: DruidSeaLevel10,
        14: DruidSeaLevel14,
    },
)
