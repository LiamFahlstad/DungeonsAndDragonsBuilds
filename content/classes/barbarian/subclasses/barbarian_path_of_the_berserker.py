from engine.features.combat_adjustments import (
    PARENT,
    AddBadgeModifiers,
    Adjustment,
    AlsoEnds,
)
from content.classes.barbarian.barbarian_features import get_rage_damage_bonus
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.conditions import Condition
from rules.damage import DamageType
from combat_effects.area import CombatArea, CombatAreaShape
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
    WeaponAttack,
)
from combat_effects.modifiers import ConditionImmunity
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import (
    RegainedOn,
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, dc_formula
from rules.dice import Dice, Die
from rules.numbers import save_dc
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.barbarian.barbarian import (
    BarbarianMulticlassBuilder,
    BarbarianCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BarbarianSubclass
from rules.abilities import Skill
from content.classes.barbarian import barbarian_features
from engine.spells.spell_list import SpellPick


class Frenzy(Feature):
    def __init__(self):
        super().__init__(
            name="Frenzy",
            origin="Path Of The Berserker Barbarian Level 3",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You use Reckless Attack while your Rage is active"),
                    (
                        "Damage",
                        "The first target you hit on your turn with a Strength-based attack takes extra damage: a number of d6s equal to your Rage Damage bonus",
                    ),
                    ("Type", "Same as the weapon or Unarmed Strike used"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "If you use Reckless Attack while your Rage is active, you deal extra damage to the first target you hit on your turn with a Strength-based attack. To determine the extra damage, roll a number of d6s equal to your Rage Damage bonus, and add them together. The damage has the same type as the weapon or Unarmed Strike used for the attack."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # "You deal extra damage to the first target you hit on your turn
        # with a Strength-based attack": it happens (no use of Rage spent, no
        # action), the weapon's or Unarmed Strike's type. Whether Reckless
        # Attack was used and the attack used Strength is the GM's.
        level = character.get_class_level(CharacterClass.BARBARIAN)
        weapon_types = (
            DamageType.BLUDGEONING,
            DamageType.PIERCING,
            DamageType.SLASHING,
        )
        return [
            CombatEffect(
                damage=(
                    CombatDamage(
                        Dice(get_rage_damage_bonus(level), Die.D6), None, weapon_types
                    ),
                ),
                spends_use=False,
                trigger=CombatTrigger(
                    TriggerEvent.HIT,
                    optional=False,
                    once_per_turn=True,
                    when=(
                        "it's your turn, you used Reckless Attack this turn and"
                        " the attack used Strength"
                    ),
                ),
                needs_conditions=("Rage",),
                notes=(
                    "The damage is the weapon's or Unarmed Strike's type. Picked"
                    " by hand after a Critical Hit, roll the dice twice.",
                ),
            )
        ]


class MindlessRage(Feature):
    def __init__(self):
        super().__init__(
            name="Mindless Rage",
            origin="Path Of The Berserker Barbarian Level 6",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "While raging",
                        "Immunity to the Charmed and Frightened conditions",
                    ),
                    (
                        "Entering Rage",
                        "If you're Charmed or Frightened, the condition ends",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You have Immunity to the Charmed and Frightened conditions while your Rage is active. If you're Charmed or Frightened when you enter your Rage, the condition ends on you."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It only changes Rage's effect.
        return []

    def combat_adjustments(self, character: CharacterView) -> tuple[Adjustment, ...]:
        # Rage (its parent) gives Immunity to Charmed and Frightened, and
        # ends them as it starts.
        immune = (Condition.CHARMED, Condition.FRIGHTENED)
        return (
            Adjustment(
                PARENT,
                (AddBadgeModifiers((ConditionImmunity(immune),)), AlsoEnds(immune)),
            ),
        )


class Retaliation(Feature):
    def __init__(self):
        super().__init__(
            name="Retaliation",
            origin="Path Of The Berserker Barbarian Level 10",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="5 Feet"
            ),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "You take damage from a creature within 5 feet of you"),
                    (
                        "Effect",
                        "Make one melee attack against it, with a weapon or an Unarmed Strike",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you take damage from a creature that is within 5 feet of you, you can take a Reaction to make one melee attack against that creature, using a weapon or an Unarmed Strike."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A row per melee weapon and the Unarmed Strike, asked after damage
        # from a creature within 5 feet; its Reaction is the activation's.
        return [
            CombatEffect(
                roll=EffectRoll.ATTACK,
                weapon=WeaponAttack(melee=True, unarmed=True),
                trigger=CombatTrigger(TriggerEvent.TAKES_DAMAGE, within_ft=5),
            )
        ]


class IntimidatingPresence(Feature):
    def __init__(self):
        super().__init__(
            name="Intimidating Presence",
            origin="Path Of The Berserker Barbarian Level 14",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="30 Feet",
                range_shape="Emanation",
            ),
            usage_tags=["control"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Strike terror with your menacing presence."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Area", "30-foot Emanation"),
                    ("Target", "Each creature of your choice in it"),
                    ("Save", f"Wisdom, DC {dc_formula(Ability.STRENGTH)}"),
                    (
                        "Failed",
                        "Frightened for 1 minute; it repeats the save at the end of each of its turns, ending the effect on a success",
                    ),
                    (
                        "Recharge",
                        "Once per Long Rest, or expend a use of Rage (no action required) to restore it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you can strike terror into others with your menacing presence and primal power. When you do so, each creature of your choice in a 30-foot Emanation originating from you must make a Wisdom saving throw (DC 8 plus your Strength modifier and Proficiency Bonus). On a failed save, a creature has the Frightened condition for 1 minute. At the end of each of the Frightened creature's turns, the creature repeats the save, ending the effect on itself on a success.\n"
            "Once you use this feature, you can't use it again until you finish a Long Rest unless you expend a use of your Rage (no action required) to restore your use of it."
        )
        return description

    def calculate_dc(self, character: CharacterView) -> int:
        strength_modifier = character.get_strength_modifier()
        proficiency_bonus = character.get_proficiency_bonus()
        return save_dc(strength_modifier, proficiency_bonus)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its own use and Bonus Action; its DC is calculate_dc's.
        return [
            CombatEffect(
                roll=EffectRoll.SAVE,
                save_ability=Ability.WISDOM,
                conditions=(CombatCondition(Condition.FRIGHTENED),),
                repeat_save=True,
                area=CombatArea(CombatAreaShape.EMANATION, 30),
                notes=(
                    "Each creature of your choice in it.",
                    "With no use left, you can expend a use of Rage (no"
                    " action required) to restore it.",
                ),
            )
        ]


@attr.dataclass
class BarbarianBerserkerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            Frenzy(),
            extends=barbarian_features.Rage,
        )


@attr.dataclass
class BarbarianBerserkerLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            MindlessRage(),
            extends=barbarian_features.Rage,
        )


@attr.dataclass
class BarbarianBerserkerLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(Retaliation())


@attr.dataclass
class BarbarianBerserkerLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            IntimidatingPresence(),
            extends=barbarian_features.Rage,
        )


class BarbarianBerserkerCustomStarterClassArgs(BarbarianCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BarbarianSubclass.PATH_OF_THE_BERSERKER.value,
            skills=skills,
        )


class BarbarianBerserkerMulticlassBuilder(BarbarianMulticlassBuilder):

    def __init__(
        self,
        barbarian_level_features: class_builder.BaseClassLevelFeatures,
        barbarian_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            barbarian_level_features=barbarian_level_features,
            barbarian_level=barbarian_level,
            subclass=BarbarianSubclass.PATH_OF_THE_BERSERKER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=BarbarianSubclass.PATH_OF_THE_BERSERKER,
    character_class=CharacterClass.BARBARIAN,
    args_class=BarbarianBerserkerCustomStarterClassArgs,
    levels={
        3: BarbarianBerserkerLevel3,
        6: BarbarianBerserkerLevel6,
        10: BarbarianBerserkerLevel10,
        14: BarbarianBerserkerLevel14,
    },
)
