from rules.damage import DamageType
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    EffectRoll,
    TurnEdge,
    TurnOf,
    WeaponAttack,
)
from combat_effects.modifiers import Resistance, AttackKind
from combat_effects.triggers import CombatTrigger, TriggerAim, TriggerEvent
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureTrigger,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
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
from engine.spells.spell_list import SpellPick


class HuntersLore(Feature):
    def __init__(self):
        super().__init__(
            name="Hunter's Lore",
            origin="Hunter Ranger Level 3",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Call upon the forces of nature to reveal certain strengths and weaknesses of your prey."
            ),
            Facts(
                (
                    ("Target", "A creature marked by your Hunter's Mark"),
                    (
                        "You learn",
                        "Whether it has any Immunities, Resistances or Vulnerabilities, and what they are",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can call upon the forces of nature to reveal certain strengths and weaknesses of your prey. While a creature is marked by your Hunter's Mark, you know whether the creature has any Immunities, Resistances, or Vulnerabilities, and if the creature has any, you know what they are."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # What its owner knows about a marked creature: nothing to put on it.
        return []


class ColossusSlayer(Feature):
    def __init__(self):
        super().__init__(
            name="Colossus Slayer",
            origin="Hunter Ranger Level 3",
            trigger=FeatureTrigger.ON_HIT,
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You hit a creature that's missing any of its Hit Points with a weapon",
                    ),
                    ("Damage", "Extra 1d8 damage from the weapon"),
                    ("Limit", "Once per turn"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your tenacity can wear down even the most resilient foes. When you hit a creature with a weapon, the weapon deals an extra 1d8 damage to the target if it's missing any of its Hit Points. You can deal this extra damage only once per turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        weapon_types = (
            DamageType.BLUDGEONING,
            DamageType.PIERCING,
            DamageType.SLASHING,
        )
        return [
            CombatEffect(
                damage=(CombatDamage("1d8", None, weapon_types),),
                # "When you hit a creature with a weapon, the weapon deals an
                # extra 1d8 damage to the target if it's missing any of its
                # Hit Points ... only once per turn": it happens, but the
                # simulator has no gate on the target's Hit Points (plan step
                # 9.12, Toll the Dead's), so the GM is asked. The hit's own
                # damage is dealt by then, hence "before this hit".
                trigger=CombatTrigger(
                    TriggerEvent.HIT,
                    optional=False,
                    attacks=AttackKind.WEAPON,
                    once_per_turn=True,
                    when="it was missing any of its Hit Points before this hit",
                ),
                notes=(
                    "The damage is the weapon's type. Picked by hand after a"
                    " Critical Hit, roll the dice twice.",
                ),
            )
        ]


class HordeBreaker(Feature):
    def __init__(self):
        super().__init__(
            name="Horde Breaker",
            origin="Hunter Ranger Level 3",
            activation=FeatureActivation(range="5 Feet"),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "Once on each of your turns, you attack with a weapon"),
                    ("Effect", "Make another attack with the same weapon"),
                    (
                        "Target",
                        "A different creature within 5 feet of the original target and within the weapon's range, that you haven't attacked this turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Once on each of your turns when you make an attack with a weapon, you can make another attack with the same weapon against a different creature that is within 5 feet of the original target, that is within the weapon's range, and that you haven't attacked this turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # "When you make an attack with a weapon": a hit or a miss. A row per
        # weapon, each after that weapon's attacks (the same weapon), on a
        # creature the GM picks. Where it stands is the GM's (9.14).
        return [
            CombatEffect(
                roll=EffectRoll.ATTACK,
                weapon=WeaponAttack(just_used=True),
                trigger=CombatTrigger(
                    TriggerEvent.HIT_OR_MISS,
                    attacks=AttackKind.WEAPON,
                    once_per_turn=True,
                    when="it's your turn",
                    aim=TriggerAim.ANOTHER,
                ),
                notes=(
                    "Against a different creature within 5 feet of the original"
                    " target and within the weapon's range, that you haven't"
                    " attacked this turn.",
                ),
            )
        ]


class EscapeTheHorde(Feature):
    def __init__(self):
        super().__init__(
            name="Escape the Horde", origin="Hunter Ranger Level 7", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Disadvantage", "On Opportunity Attacks against you"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "Opportunity Attacks have Disadvantage against you."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class MultiattackDefense(Feature):
    def __init__(self):
        super().__init__(
            name="Multiattack Defense",
            origin="Hunter Ranger Level 7",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "A creature hits you with an attack roll"),
                    (
                        "Effect",
                        "That creature has Disadvantage on all other attack rolls against you this turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When a creature hits you with an attack roll, that creature has Disadvantage on all other attack rolls against you this turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class SuperiorHuntersPrey(Feature):
    def __init__(self):
        super().__init__(
            name="Superior Hunter's Prey",
            origin="Hunter Ranger Level 11",
            activation=FeatureActivation(range="30 Feet"),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "Once per turn, you deal damage to a creature marked by your Hunter's Mark",
                    ),
                    (
                        "Effect",
                        "Also deal the spell's extra damage to a different creature you can see within 30 feet of the first",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Once per turn when you deal damage to a creature marked by your Hunter's Mark, you can also deal that spell's extra damage to a different creature that you can see within 30 feet of the first creature."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class SuperiorHuntersDefense(Feature):
    def __init__(self):
        super().__init__(
            name="Superior Hunter's Defense",
            origin="Hunter Ranger Level 15",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, duration="Until End of Current Turn"
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "You take damage"),
                    (
                        "Effect",
                        "Resistance to that damage and any other damage of the same type until the end of the current turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you take damage, you can take a Reaction to give yourself Resistance to that damage and any other damage of the same type until the end of the current turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A row per type, each asked before damage of its type is dealt, so
        # the Resistance counts against "that damage" too.
        return [
            CombatEffect(
                name=f"Superior Hunter's Defense: {damage_type.value}",
                conditions=(
                    CombatCondition(
                        "Superior Hunter's Defense",
                        until=(TurnEdge.END, TurnOf.CURRENT),
                        modifiers=(Resistance((damage_type,)),),
                    ),
                ),
                targets_self=True,
                trigger=CombatTrigger(
                    TriggerEvent.WOULD_TAKE_DAMAGE, damage_types=(damage_type,)
                ),
            )
            for damage_type in DamageType
        ]


@attr.dataclass
class ColossusSlayerChoice:
    pass


@attr.dataclass
class HordeBreakerChoice:
    pass


@attr.dataclass
class EscapeTheHordeChoice:
    pass


@attr.dataclass
class MultiattackDefenseChoice:
    pass


@attr.dataclass
class RangerHunterLevel3(class_builder.SubclassLevel3):
    hunters_prey: ColossusSlayerChoice | HordeBreakerChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(HuntersLore())
        if isinstance(self.hunters_prey, HordeBreakerChoice):
            data.add_feature(HordeBreaker())
        else:
            data.add_feature(ColossusSlayer())


@attr.dataclass
class RangerHunterLevel7(class_builder.SubclassLevel7):
    defensive_tactics: EscapeTheHordeChoice | MultiattackDefenseChoice

    def add_features(
        self,
        data: Grants,
    ) -> None:
        if isinstance(self.defensive_tactics, MultiattackDefenseChoice):
            data.add_feature(MultiattackDefense())
        else:
            data.add_feature(EscapeTheHorde())


@attr.dataclass
class RangerHunterLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SuperiorHuntersPrey())


@attr.dataclass
class RangerHunterLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SuperiorHuntersDefense())


class RangerHunterCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.HUNTER.value,
            skills=skills,
        )


class RangerHunterMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.HUNTER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RangerSubclass.HUNTER,
    character_class=CharacterClass.RANGER,
    args_class=RangerHunterCustomStarterClassArgs,
    levels={
        3: RangerHunterLevel3,
        7: RangerHunterLevel7,
        11: RangerHunterLevel11,
        15: RangerHunterLevel15,
    },
)
