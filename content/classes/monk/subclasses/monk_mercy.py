from content.classes.monk.monk_features import MARTIAL_ARTS_DIE
from rules.damage import DamageType
from rules.abilities import Skill
from combat_effects.combat_effect import (
    CombatDamage,
    CombatEffect,
    CombatHitPoints,
    CombatTargets,
)
from combat_effects.modifiers import AttackKind
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
)
from engine.features.improvements import SkillProficiency
from content.items.weapons import WeaponDamageRolls
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.monk.monk import MonkMulticlassBuilder, MonkCustomStarterClassArgs
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass, CharacterClass
from content.classes.monk import monk_features
from engine.spells.spell_list import SpellPick

LEVEL_TO_MARTIAL_ARTS_DIE = {
    1: WeaponDamageRolls.D6,
    2: WeaponDamageRolls.D6,
    3: WeaponDamageRolls.D6,
    4: WeaponDamageRolls.D6,
    5: WeaponDamageRolls.D8,
    6: WeaponDamageRolls.D8,
    7: WeaponDamageRolls.D8,
    8: WeaponDamageRolls.D8,
    9: WeaponDamageRolls.D8,
    10: WeaponDamageRolls.D8,
    11: WeaponDamageRolls.D10,
    12: WeaponDamageRolls.D10,
    13: WeaponDamageRolls.D10,
    14: WeaponDamageRolls.D10,
    15: WeaponDamageRolls.D10,
    16: WeaponDamageRolls.D10,
    17: WeaponDamageRolls.D12,
    18: WeaponDamageRolls.D12,
    19: WeaponDamageRolls.D12,
    20: WeaponDamageRolls.D12,
}

LEVEL_TO_FOCUS_POINTS = {
    1: 0,
    2: 2,
    3: 3,
    4: 4,
    5: 5,
    6: 6,
    7: 7,
    8: 8,
    9: 9,
    10: 10,
    11: 11,
    12: 12,
    13: 13,
    14: 14,
    15: 15,
    16: 16,
    17: 17,
    18: 18,
    19: 19,
    20: 20,
}


class HandOfHarm(Feature):
    def __init__(self):
        super().__init__(
            name="Hand of Harm",
            origin="Warrior of Mercy Monk Level 3",
            usage_tags=["damage"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "Once per turn, you hit a creature with an Unarmed Strike and deal damage",
                    ),
                    ("Cost", "1 Focus Point"),
                    (
                        "Damage",
                        "Extra Necrotic damage: one roll of your Martial Arts die + Wisdom modifier",
                    ),
                    (
                        "From Monk level 6",
                        "You can also give the target the Poisoned condition until the end of your next turn (Physician's Touch)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Once per turn when you hit a creature with an Unarmed Strike and deal damage, you can expend 1 Focus Point to deal extra Necrotic damage equal to one roll of your Martial Arts die plus your Wisdom modifier."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A use of Monk's Focus (its parent): 1 Focus Point, asked as an
        # Unarmed Strike hits and deals damage, once per turn: one roll of
        # the Martial Arts die + Wisdom modifier.
        amount = MARTIAL_ARTS_DIE.at(character) + character.get_wisdom_modifier()
        return [
            CombatEffect(
                damage=(CombatDamage(amount, DamageType.NECROTIC),),
                trigger=CombatTrigger(
                    TriggerEvent.HIT,
                    attacks=AttackKind.UNARMED,
                    needs_damage=True,
                    once_per_turn=True,
                ),
            )
        ]


class HandOfHealing(Feature):
    def __init__(self):
        super().__init__(
            name="Hand of Healing",
            origin="Warrior of Mercy Monk Level 3",
            activation=FeatureActivation(action_type=ActionType.ACTION, range="Touch"),
            usage_tags=["heal"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Cost", "1 Focus Point"),
                    ("Target", "A creature you touch"),
                    ("Heal", "One roll of your Martial Arts die + Wisdom modifier"),
                    (
                        "Flurry of Blows",
                        "Replace one of its Unarmed Strikes with a use of this feature, at no Focus Point cost",
                    ),
                    (
                        "From Monk level 6",
                        "Also end one condition on the creature: Blinded, Deafened, Paralyzed, Poisoned or Stunned (Physician's Touch)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Magic action, you can expend 1 Focus Point to touch a creature and restore a number of Hit Points equal to a roll of your Martial Arts die plus your Wisdom modifier.\n"
            "When you use your Flurry of Blows, you can replace one of the Unarmed Strikes with a use of this feature without expending a Focus Point for the healing."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A use of Monk's Focus (its parent), 1 Focus Point, with its own
        # Magic action; or, in place of one Unarmed Strike of Flurry of
        # Blows, free and part of Flurry's Bonus Action. A roll of the
        # Martial Arts die + Wisdom modifier.
        healing = CombatHitPoints(
            MARTIAL_ARTS_DIE.at(character) + character.get_wisdom_modifier()
        )
        return [
            CombatEffect(healing=healing, targets=CombatTargets(1)),
            CombatEffect(
                name="Hand of Healing (Flurry of Blows)",
                healing=healing,
                targets=CombatTargets(1),
                action_type=ActionType.NO_ACTION,
                spends_use=False,
                notes=(
                    "In place of one of the Unarmed Strikes of your Flurry of"
                    " Blows: a creature you touch.",
                ),
            ),
        ]


class ImplementsOfMercy(Feature):
    def __init__(self):
        super().__init__(
            name="Implements of Mercy", origin="Warrior of Mercy Monk Level 3"
        )
        self._skill_proficiencies = SkillProficiency([Skill.INSIGHT, Skill.MEDICINE])

    def apply(self, ledger_writer: LedgerWriter):
        self._skill_proficiencies.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Skills", "Proficiency in Insight and Medicine"),
                    ("Tools", "Proficiency with the Herbalism Kit"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain proficiency in the Insight and Medicine skills and proficiency with the Herbalism Kit."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Proficiencies only.
        return []


class PhysiciansTouch(Feature):
    def __init__(self):
        super().__init__(
            name="Physician's Touch",
            origin="Warrior of Mercy Monk Level 6",
            activation=FeatureActivation(duration="Until End of Next Turn"),
            usage_tags=["control", "heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your Hand of Harm and Hand of Healing improve."),
            Facts(
                (
                    (
                        "Hand of Harm",
                        "Also give the creature the Poisoned condition until the end of your next turn",
                    ),
                    (
                        "Hand of Healing",
                        "Also end one condition on the creature you heal: Blinded, Deafened, Paralyzed, Poisoned or Stunned",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Hand of Harm and Hand of Healing improve, as detailed below.\n"
            "Hand of Harm. When you use Hand of Harm on a creature, you can also give that creature the Poisoned condition until the end of your next turn.\n"
            "Hand of Healing. When you use Hand of Healing, you can also end one of the following conditions on the creature you heal: Blinded, Deafened, Paralyzed, Poisoned, or Stunned."
        )
        return description


class FlurryOfHealingAndHarm(Feature):
    def __init__(self):
        super().__init__(
            name="Flurry of Healing and Harm",
            origin="Warrior of Mercy Monk Level 11",
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Wisdom modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Facts(
                (
                    (
                        "Healing",
                        "Replace each Flurry of Blows Unarmed Strike with Hand of Healing, without spending Focus Points on the healing",
                    ),
                    (
                        "Harm",
                        "When a Flurry of Blows strike deals damage, use Hand of Harm without spending a Focus Point (still once per turn)",
                    ),
                    (
                        "Uses",
                        "Wisdom modifier (minimum once) times per Long Rest, in total",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you use Flurry of Blows, you can replace each of the Unarmed Strikes with a use of Hand of Healing without expending Focus Points for the healing.\n"
            "In addition, when you make an Unarmed Strike with Flurry of Blows and deal damage, you can use Hand of Harm with that strike without expending a Focus Point for Hand of Harm. You can still use Hand of Harm only once per turn.\n"
            "You can use these benefits a total number of times equal to your Wisdom modifier (minimum of once). You regain all expended uses when you finish a Long Rest."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Each benefit spends one of its own uses, no Focus Point, as part
        # of Flurry of Blows (no action of its own). Hand of Healing's and
        # Hand of Harm's amount: the Martial Arts die + Wisdom modifier.
        amount = MARTIAL_ARTS_DIE.at(character) + character.get_wisdom_modifier()
        return [
            CombatEffect(
                name="Flurry of Healing and Harm: Hand of Healing",
                healing=CombatHitPoints(amount),
                targets=CombatTargets(1),
                action_type=ActionType.NO_ACTION,
                notes=(
                    "In place of an Unarmed Strike of your Flurry of Blows: a"
                    " creature you touch.",
                ),
            ),
            CombatEffect(
                name="Flurry of Healing and Harm: Hand of Harm",
                damage=(CombatDamage(amount, DamageType.NECROTIC),),
                action_type=ActionType.NO_ACTION,
                trigger=CombatTrigger(
                    TriggerEvent.HIT,
                    attacks=AttackKind.UNARMED,
                    needs_damage=True,
                    once_per_turn=True,
                    when=(
                        "it was an Unarmed Strike of your Flurry of Blows and you"
                        " haven't used Hand of Harm this turn"
                    ),
                ),
            ),
        ]

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_wisdom_modifier())


class HandOfUltimateMercy(Feature):
    def __init__(self):
        super().__init__(
            name="Hand of Ultimate Mercy",
            origin="Warrior of Mercy Monk Level 17",
            activation=FeatureActivation(action_type=ActionType.ACTION, range="Touch"),
            usage_tags=["heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Cost", "5 Focus Points"),
                    (
                        "Target",
                        "The corpse of a creature that died in the past 24 hours, which you touch",
                    ),
                    (
                        "Effect",
                        "It returns to life with 4d10 + Wisdom modifier Hit Points, cured of Blinded, Deafened, Paralyzed, Poisoned and Stunned",
                    ),
                    ("Limit", "Once per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your mastery of life energy opens the door to the ultimate mercy. As a Magic action, you can touch the corpse of a creature that died within the past 24 hours and expend 5 Focus Points. The creature then returns to life with a number of Hit Points equal to 4d10 plus your Wisdom modifier. If the creature died with any of the following conditions, the creature revives with the conditions removed: Blinded, Deafened, Paralyzed, Poisoned, and Stunned.\n"
            "Once you use this feature, you can't use it again until you finish a Long Rest."
        )
        return description


@attr.dataclass
class MonkMercyLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(HandOfHarm(), extends=monk_features.MonksFocus)
        data.add_feature(HandOfHealing(), extends=monk_features.MonksFocus)
        data.add_feature(ImplementsOfMercy())


@attr.dataclass
class MonkMercyLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PhysiciansTouch(),
            extends=HandOfHarm,
        )


@attr.dataclass
class MonkMercyLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FlurryOfHealingAndHarm())


@attr.dataclass
class MonkMercyLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(HandOfUltimateMercy(), extends=monk_features.MonksFocus)


class MonkMercyCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass.MERCY.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
        )


class MonkMercyMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass.MERCY.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=MonkSubclass.MERCY,
    character_class=CharacterClass.MONK,
    args_class=MonkMercyCustomStarterClassArgs,
    levels={
        3: MonkMercyLevel3,
        6: MonkMercyLevel6,
        11: MonkMercyLevel11,
        17: MonkMercyLevel17,
    },
)
