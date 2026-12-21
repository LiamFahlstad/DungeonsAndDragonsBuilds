from rules.abilities import Ability
from rules.damage import DamageType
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
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    CombatPush,
    EffectRoll,
)
from combat_effects.modifiers import EndEvent, EndsWhen
from combat_effects.triggers import CombatTrigger, TriggerEvent
from combat_effects.standard_action_effects import dash_condition, disengage_condition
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
from content.classes.druid.druid import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from engine.character.grants import Grants
from rules.classes import DruidSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.druid import druid_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick

VERMIN_SPELLS_SOURCE = "Circle of Vermin Spells table"


class CircleOfVerminSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Circle of Vermin Spells", origin="Circle of Vermin Druid Level 3"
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
                        "Animal Friendship, Animal Messenger, Expeditious Retreat, Pass without Trace",
                    ),
                    ("5", "Conjure Animals, Fear"),
                    ("7", "Conjure Vermin, Phantasmal Killer"),
                    ("9", "Insect Plague, Yolande's Regal Presence"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you reach a Druid level specified in the Circle of Vermin Spells table, you thereafter always have the listed spells prepared."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It only grants spells, which are in the picker as spells.
        return []


class VerminCompanions(Feature):
    def __init__(self):
        super().__init__(
            name="Vermin Companions",
            origin="Circle of Vermin Druid Level 3",
            usage_tags=["control", "damage", "summon"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "When you cast Find Familiar with Wild Companion, your familiar can take a swarm form: Swarm of Bats, Swarm of Piranhas or Swarm of Rats. It keeps the normal benefits of Find Familiar and gains these."
            ),
            Facts(
                (
                    (
                        "Biting Menace",
                        "If the swarm is in another creature's space when it ends its turn, that creature takes 1d10 Piercing damage",
                    ),
                    (
                        "Underfoot",
                        "A 5-foot Emanation from the swarm is Difficult Terrain for your enemies, unless the swarm is Incapacitated or its Speed is 0",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you use your Wild Companion feature to cast Find Familiar, you can choose one of the normal forms for your familiar or one of the following special forms: Swarm of Bats, Swarm of Piranhas, or Swarm of Rats. In addition to the normal benefits of the Find Familiar spell, when your familiar uses a swarm form, it gains the following benefits.\n"
            "Biting Menace. If the swarm is occupying another creature’s space when the swarm ends its turn, that creature takes 1d10 Piercing damage.\n"
            "Underfoot. The space within a 5-foot Emanation originating from the swarm is Difficult Terrain for your enemies, unless the swarm has the Incapacitated condition or its Speed is reduced to 0."
        )
        return description


class StrengthenedSwarm(Feature):
    def __init__(self):
        super().__init__(
            name="Strengthened Swarm",
            origin="Circle of Vermin Druid Level 6",
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Vermin Companions grants these benefits while you have a familiar in a swarm form summoned."
            ),
            Facts(
                (
                    (
                        "Greater Vigor",
                        "When you summon the swarm, its Hit Points and Hit Point maximum increase by three times your Druid level, and it gains a bonus to AC equal to your Wisdom modifier",
                    ),
                    (
                        "Scamper",
                        "You gain a Climb Speed equal to your Speed, and can move up, down and across vertical surfaces and along ceilings with your hands free",
                    ),
                    (
                        "Vile Bites",
                        "Each time Biting Menace deals damage, choose Piercing or Necrotic",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Vermin Companions feature grants the following benefits while you have a familiar with a swarm form summoned.\n"
            "Greater Vigor. When you summon your swarm familiar, its Hit Points and Hit Point maximum increases by a number equal to three times your Druid level. In addition, it gains a bonus to its AC equal to your Wisdom modifier.\n"
            "Scamper. You gain the ability to move up, down, and across vertical surfaces and along ceilings, while leaving your hands free. You also gain a Climb Speed equal to your Speed.\n"
            "Vile Bites. Your swarm familiar’s Biting Menace can deal its normal damage type or Necrotic damage. You make this choice each time your swarm familiar deals damage."
        )
        return description


class VerminProtectors(Feature):
    def __init__(self):
        super().__init__(
            name="Vermin Protectors",
            origin="Circle of Vermin Druid Level 10",
            usage_tags=["buff", "control", "damage"],
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(
                    10, TimeUnit.MINUTE, or_until="Until Dismissed/Incapacitated"
                ),
                range="5 Feet",
                range_shape="Emanation",
            ),
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Manifesting it spends the use and the Bonus Action. The Emanation
        # itself does nothing to the creatures in it.
        manifest = self.name
        return [
            CombatEffect(
                name=manifest,
                conditions=(
                    CombatCondition(
                        manifest,
                        duration_seconds=10 * 60,
                        modifiers=(EndsWhen((EndEvent.INCAPACITATED,)),),
                    ),
                ),
                targets_self=True,
                notes=(
                    "It ends early if you dismiss it (no action required) or"
                    " manifest it again.",
                    "With no use left, you can expend a use of Wild Shape (no"
                    " action required) to restore it.",
                ),
            ),
            # Cloak of Scurrying Limbs: "you can take the Disengage and Dash
            # actions as part of that Bonus Action", so no action of its own.
            # Its badges last the turn, not the 10 minutes: a row of its own.
            CombatEffect(
                name="Vermin Protectors: Disengage and Dash as it manifests",
                conditions=(disengage_condition(), dash_condition()),
                targets_self=True,
                action_type=ActionType.NO_ACTION,
                spends_use=False,
                trigger=CombatTrigger(TriggerEvent.USES, after=manifest),
            ),
            # "While the Emanation is active, you can take a Bonus Action to
            # take both of those actions": no use spent.
            CombatEffect(
                name="Vermin Protectors: Disengage and Dash",
                conditions=(disengage_condition(), dash_condition()),
                targets_self=True,
                spends_use=False,
                notes=("Only while your Vermin Protectors is active.",),
            ),
            # Infectious Bites: "you can" on each hit, no use and no action.
            # The spell save DC is the picker's. The swarm familiar's Biting
            # Menace isn't an event the simulator sees (the familiar's trait
            # isn't on any stat block), so that occasion is picked by hand.
            CombatEffect(
                name="Vermin Protectors: Infectious Bites",
                roll=EffectRoll.SAVE,
                save_ability=Ability.CONSTITUTION,
                damage=(CombatDamage("1d8", DamageType.NECROTIC),),
                push=CombatPush(10),
                action_type=ActionType.NO_ACTION,
                spends_use=False,
                trigger=CombatTrigger(
                    TriggerEvent.HIT, when="your Vermin Protectors is active"
                ),
                notes=(
                    "You can also use it on a creature your swarm familiar deals"
                    " damage to with Biting Menace, while your Vermin"
                    " Protectors is active.",
                ),
            ),
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The use box is in the panel below.
        return [
            Paragraph(
                "Surround yourself with a swarm of intangible nature spirits that look like vermin of your choice."
            ),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Area", "5-foot Emanation from you"),
                    (
                        "Duration",
                        "10 minutes. Ends early if you dismiss it (no action required), manifest it again, or have the Incapacitated condition.",
                    ),
                    (
                        "Restore",
                        "Expend a use of Wild Shape to restore the use (no action required)",
                    ),
                )
            ),
            Option(
                "Cloak of Scurrying Limbs",
                (
                    Facts(
                        (
                            (
                                "Effect",
                                "Take the Disengage and Dash actions as part of the Bonus Action that manifests the Emanation",
                            ),
                            (
                                "Later turns",
                                "While it's active, take both actions with one Bonus Action",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Infectious Bites",
                (
                    Facts(
                        (
                            (
                                "Trigger",
                                "You hit a creature with a melee or ranged attack roll, or your swarm familiar deals damage with Biting Menace",
                            ),
                            ("Target", "That creature"),
                            (
                                "Save",
                                f"Constitution, DC {dc_formula(Ability.WISDOM)}",
                            ),
                            (
                                "Failure",
                                "1d8 Necrotic damage, and it's pushed 10 feet away from you",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you can manifest a 5-foot Emanation that appears as a swarm of intangible nature spirits (appearing as vermin of your choice) that surrounds you for 10 minutes. It ends early if you dismiss it (no action required), manifest it again, or have the Incapacitated condition. While active, the spirits confer the following benefits.\n"
            "Cloak of Scurrying Limbs. When you manifest the Emanation, you can take the Disengage and Dash actions as part of that Bonus Action. While the Emanation is active, you can take a Bonus Action to take both of those actions.\n"
            "Infectious Bites. When you hit a creature with a melee or ranged attack roll or your swarm familiar deals damage using Biting Menace, you can confer an infestation of your spirit swarm to the target. The target must succeed on a Constitution saving throw against your spell save DC, or it takes 1d8 Necrotic damage and is pushed 10 feet away from you.\n"
            "Once you use this feature, you can’t do so again until you finish a Long Rest. You can also restore a use of the feature by expending a use of Wild Shape (no action required)."
        )
        return description


class VerminDominion(Feature):
    def __init__(self):
        super().__init__(
            name="Vermin Dominion",
            origin="Circle of Vermin Druid Level 14",
            usage_tags=["buff", "control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Vermin Companions grants these benefits while you have a familiar in a swarm form summoned."
            ),
            Facts(
                (
                    (
                        "Biting Assault",
                        f"When Biting Menace deals damage, the target makes a Strength save (DC {dc_formula(Ability.WISDOM)}) or has the Prone condition",
                    ),
                    (
                        "Swarm Defense",
                        "While Vermin Protectors is active, you have Resistance to Bludgeoning, Piercing and Slashing damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Vermin Companions feature grants the following benefits while you have a familiar with a swarm form summoned.\n"
            "Biting Assault. When your swarm familiar deals damage using Biting Menace, the target must succeed on a Strength saving throw against your spell save DC or have the Prone condition.\n"
            "Swarm Defense. While Vermin Protectors is active, you gain Resistance to Bludgeoning, Piercing, and Slashing damage."
        )
        return description


@attr.dataclass
class DruidVerminLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(CircleOfVerminSpells())
        data.add_feature(
            VerminCompanions(),
            extends=druid_features.WildCompanion,
        )
        data.add_spell(Spells.AnimalFriendship, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.AnimalMessenger, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.ExpeditiousRetreat, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.PassWithoutTrace, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureAnimals, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.Fear, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            StrengthenedSwarm(),
            extends=VerminCompanions,
        )


@attr.dataclass
class DruidVerminLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConjureVermin, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.PhantasmalKiller, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.InsectPlague, source=VERMIN_SPELLS_SOURCE)
        data.add_spell(Spells.YolandesRegalPresence, source=VERMIN_SPELLS_SOURCE)


@attr.dataclass
class DruidVerminLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(VerminProtectors())


@attr.dataclass
class DruidVerminLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            VerminDominion(),
            extends=VerminCompanions,
        )


class DruidVerminCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.VERMIN.value,
            skills=skills,
        )


class DruidVerminMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.VERMIN.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=DruidSubclass.VERMIN,
    character_class=CharacterClass.DRUID,
    args_class=DruidVerminCustomStarterClassArgs,
    levels={
        3: DruidVerminLevel3,
        5: DruidVerminLevel5,
        6: DruidVerminLevel6,
        7: DruidVerminLevel7,
        9: DruidVerminLevel9,
        10: DruidVerminLevel10,
        14: DruidVerminLevel14,
    },
)
