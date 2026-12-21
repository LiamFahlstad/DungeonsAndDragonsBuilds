from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.damage import DamageType
from combat_effects.area import CombatArea, CombatAreaShape
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
    TurnEdge,
    TurnOf,
)
from combat_effects.modifiers import D20Mode, D20Test, RollMode
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
)
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table, dc_formula
from rules.dice import Dice, Die
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.cleric.cleric import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass
from rules.abilities import Skill
from content.classes.cleric import cleric_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class LightDomainSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Light Domain Spells", origin="Light Domain Cleric Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The spells cleric_light.py grants at each Cleric level.
        return [
            Paragraph(
                "From the Cleric level shown, you always have these spells prepared."
            ),
            Table(
                ("Cleric level", "Spells"),
                (
                    (
                        "3",
                        "Burning Hands, Faerie Fire, Scorching Ray, See Invisibility",
                    ),
                    ("5", "Daylight, Fireball"),
                    ("7", "Arcane Eye, Wall of Fire"),
                    ("9", "Flame Strike, Scrying"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your connection to this divine domain ensures you always have certain spells ready. When you reach a Cleric level specified in the Light Domain Spells table, you thereafter always have the listed spells prepared."
        return description


class RadianceOfTheDawn(Feature):
    def __init__(self):
        super().__init__(
            name="Radiance of the Dawn",
            origin="Light Domain Cleric Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, range="30 Feet", range_shape="Emanation"
            ),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Use Channel Divinity to burst with searing light."),
            Facts(
                (
                    ("Cost", "One use of Channel Divinity"),
                    ("Action", "Magic action, presenting your Holy Symbol"),
                    ("Area", "30-foot Emanation from you"),
                    (
                        "Darkness",
                        "Any magical Darkness in the area (such as from the Darkness spell) is dispelled",
                    ),
                    ("Target", "Each creature of your choice in the area"),
                    (
                        "Save",
                        f"Constitution save against your spell save DC ({dc_formula(Ability.WISDOM)})",
                    ),
                    ("Failed", "2d10 + Cleric level Radiant damage"),
                    ("Succeeded", "Half damage"),
                )
            ),
        ]

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.WISDOM)

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A use of Channel Divinity, which it's granted as an extension of.
        level = character.get_class_level(CharacterClass.CLERIC)
        return [
            CombatEffect(
                roll=EffectRoll.SAVE,
                save_ability=Ability.CONSTITUTION,
                half_on_success=True,
                damage=(CombatDamage(Dice(2, Die.D10) + level, DamageType.RADIANT),),
                area=CombatArea(CombatAreaShape.EMANATION, 30),
                notes=(
                    "Each creature of your choice in a 30-foot Emanation from"
                    " you. Magical Darkness in it is dispelled.",
                ),
            )
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "As a Magic action, you present your Holy Symbol and expend a use of your Channel Divinity to emit a flash of light in a 30-foot Emanation originating from yourself. Any magical Darkness—such as that created by the Darkness spell—in that area is dispelled. Additionally, each creature of your choice in that area must make a Constitution saving throw, taking Radiant damage equal to 2d10 plus your Cleric level on a failed save or half as much damage on a successful one."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class WardingFlare(Feature):
    def __init__(self):
        super().__init__(
            name="Warding Flare",
            origin="Light Domain Cleric Level 3",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["control"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Wisdom modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The uses panel doesn't give the minimum, so Uses spells it out.
        return [
            Paragraph("Flare light to throw off an attack."),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "A creature you can see within 30 feet makes an attack roll",
                    ),
                    (
                        "Effect",
                        "Impose Disadvantage on that roll, before it hits or misses",
                    ),
                    ("Uses", "Wisdom modifier (minimum once) per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When a creature that you can see within 30 feet of yourself makes an attack roll, you can take a Reaction to impose Disadvantage on the attack roll, causing light to flare before it hits or misses.\n"
            "You can use this feature a number of times equal to your Wisdom modifier (minimum of once). You regain all expended uses when you finish a Long Rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_wisdom_modifier())

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Asked as an enemy's attack roll is about to be rolled; its badge on
        # the attacker is that one roll's Disadvantage, used up by it.
        return [
            CombatEffect(
                conditions=(
                    CombatCondition(
                        self.name,
                        until=(TurnEdge.END, TurnOf.TARGET),
                        modifiers=(
                            D20Mode(
                                (D20Test.ATTACK_ROLL,),
                                RollMode.DISADVANTAGE,
                                once=True,
                            ),
                        ),
                    ),
                ),
                trigger=CombatTrigger(
                    TriggerEvent.ATTACKS,
                    enemy_only=True,
                    within_ft=30,
                    sees=True,
                ),
                notes=(
                    "Picked by hand, pick the attacker before its roll: the"
                    " badge gives that roll Disadvantage. A roll typed in"
                    " isn't asked about; roll it with Disadvantage.",
                ),
            )
        ]


class ImprovedWardingFlare(Feature):
    def __init__(self):
        super().__init__(
            name="Improved Warding Flare",
            origin="Light Domain Cleric Level 6",
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Recharge",
                        "Warding Flare regains all its uses on a Short or Long Rest",
                    ),
                    (
                        "Temporary HP",
                        "When you use Warding Flare, you can give the target of the triggering attack 2d6 + Wisdom modifier Temporary Hit Points",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You regain all expended uses of your Warding Flare when you finish a Short or Long Rest.\n"
            "In addition, whenever you use Warding Flare, you can give the target of the triggering attack a number of Temporary Hit Points equal to 2d6 plus your Wisdom modifier."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class CoronaOfLight(Feature):
    def __init__(self):
        super().__init__(
            name="Corona of Light",
            origin="Light Domain Cleric Level 17",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="60 Feet",
                range_shape="Radius",
            ),
            usage_tags=["control"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Wisdom modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Paragraph("Emit an aura of sunlight."),
            Facts(
                (
                    ("Action", "Magic action"),
                    (
                        "Duration",
                        "1 minute, or until you dismiss it (no action required)",
                    ),
                    ("Light", "Bright Light 60 feet and Dim Light 30 feet more"),
                    (
                        "Effect",
                        "Enemies in the Bright Light have Disadvantage on saves against Radiance of the Dawn and spells that deal Fire or Radiant damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Magic action, you cause yourself to emit an aura of sunlight that lasts for 1 minute or until you dismiss it (no action required). You emit Bright Light in a 60-foot radius and Dim Light for an additional 30 feet. Your enemies in the Bright Light have Disadvantage on saving throws against your Radiance of the Dawn and any spell that deals Fire or Radiant damage.\n"
            "You can use this feature a number of times based on your Wisdom modifier, and you regain all expended uses when you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_wisdom_modifier())


@attr.dataclass
class ClericLightLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BurningHands)
        data.add_spell(Spells.FaerieFire)
        data.add_spell(Spells.ScorchingRay)
        data.add_spell(Spells.SeeInvisibility)
        data.add_feature(
            RadianceOfTheDawn(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(WardingFlare())


@attr.dataclass
class ClericLightLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Daylight)
        data.add_spell(Spells.Fireball)


@attr.dataclass
class ClericLightLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ImprovedWardingFlare(),
            extends=WardingFlare,
        )


@attr.dataclass
class ClericLightLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class ClericLightLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FlameStrike)
        data.add_spell(Spells.Scrying)


@attr.dataclass
class ClericLightLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(CoronaOfLight())


class ClericLightCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.LIGHT.value,
            skills=skills,
        )


class ClericLightMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.LIGHT.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ClericSubclass.LIGHT,
    character_class=CharacterClass.CLERIC,
    args_class=ClericLightCustomStarterClassArgs,
    levels={
        3: ClericLightLevel3,
        5: ClericLightLevel5,
        6: ClericLightLevel6,
        7: ClericLightLevel7,
        9: ClericLightLevel9,
        17: ClericLightLevel17,
    },
)
