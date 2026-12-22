from rules.dice import Die, Dice
from engine.features.feature import (
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    ActionType,
    RegainedOn,
    FeatureDice,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import (
    AbilityScoreBonus,
    MultiAbilityArmorClass,
    SavingThrowProficiency,
    SpeedBonus,
    WeaponMinimumDamageDie,
)
from content.items.weapons import WeaponDamageRolls
from rules.weapons import WeaponProperty, WeaponTraits, WeaponType
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.conditions import Condition
from rules.numbers import levels_gained, MAX_LEVEL, save_dc
from engine.character.view import CharacterView
from engine.ledger.ledger_writer import LedgerWriter
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    CombatEffect,
    CombatHitPoints,
    CombatInstances,
    CombatRegain,
    EffectRoll,
    TurnEdge,
    TurnOf,
)
from combat_effects.modifiers import (
    AttackKind,
    AttacksAgainst,
    Modifier,
    RollMode,
    Speed,
    Evasion as EvasionModifier,
)
from combat_effects.triggers import CombatTrigger, TriggerEvent
from combat_effects.standard_action_effects import (
    dash_condition,
    disengage_condition,
    dodge_condition,
)
from rules.damage import DamageType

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


MARTIAL_ARTS_DIE = FeatureDice.from_function(
    "Martial Arts Die",
    lambda level: LEVEL_TO_MARTIAL_ARTS_DIE[level].value,
    scales_with=CharacterClass.MONK,
)


def unarmed_strike(character: CharacterView) -> tuple[int, Dice]:
    """The attack bonus and damage of an Unarmed Strike with Martial Arts:
    the Martial Arts die, and the better of Strength and Dexterity
    (Dexterous Attacks)."""
    modifier = max(
        character.get_strength_modifier(), character.get_dexterity_modifier()
    )
    bonus = modifier + character.get_proficiency_bonus()
    return bonus, MARTIAL_ARTS_DIE.at(character) + modifier


def is_monk_weapon(weapon: WeaponTraits) -> bool:
    """An Unarmed Strike or a Monk weapon: a Simple Melee weapon, or a
    Martial Melee weapon with the Light property."""
    if weapon.is_unarmed_strike:
        return True
    if weapon.weapon_type == WeaponType.SIMPLE_MELEE:
        return True
    return (
        weapon.weapon_type == WeaponType.MARTIAL_MELEE
        and WeaponProperty.LIGHT in weapon.properties
    )


class MartialArts(Feature):
    def __init__(self):
        super().__init__(
            name="Martial Arts", origin="Monk Level 1", dice=MARTIAL_ARTS_DIE
        )
        # Martial Arts Die and Dexterous Attacks: the die for the Monk level
        # + Strength or Dexterity, whichever class the character started as.
        self._martial_arts_strike = WeaponMinimumDamageDie(
            is_monk_weapon,
            lambda character: LEVEL_TO_MARTIAL_ARTS_DIE[
                character.class_levels.get_class_level(CharacterClass.MONK)
            ],
            (Ability.STRENGTH, Ability.DEXTERITY),
            "Martial Arts",
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._martial_arts_strike.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The Martial Arts die is in the panel below.
        return [
            Paragraph("Fight with your Unarmed Strike and Monk weapons."),
            Facts(
                (
                    (
                        "Monk weapons",
                        "Simple Melee weapons, and Martial Melee weapons with the Light property",
                    ),
                    (
                        "Requirement",
                        "You're unarmed or wielding only Monk weapons, and you aren't wearing armor or wielding a Shield",
                    ),
                )
            ),
            Option(
                "Benefits",
                (
                    Facts(
                        (
                            (
                                "Bonus strike",
                                "Make an Unarmed Strike as a Bonus Action",
                            ),
                            (
                                "Damage",
                                "Roll your Martial Arts die (see Dice below) in place of the normal damage of your Unarmed Strike or Monk weapons",
                            ),
                            (
                                "Dexterity",
                                "Use Dexterity instead of Strength for the attack and damage rolls of Unarmed Strikes and Monk weapons, and for the save DC of your Grapple and Shove",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your practice of martial arts gives you mastery of combat styles that use your Unarmed Strike and Monk weapons, which are the following:\n"
            "    * Simple Melee weapons\n"
            "    * Martial Melee weapons that have the Light property\n"
            "You gain the following benefits while you are unarmed or wielding only Monk weapons and you aren't wearing armor or wielding a Shield.\n"
            "    * Bonus Unarmed Strike. You can make an Unarmed Strike as a Bonus Action.\n"
            "    * Martial Arts Die. You can roll a die in place of the normal damage of your Unarmed Strike or Monk weapons. This die changes as you gain Monk levels, as shown in the Martial Arts column of the Monk Features table.\n"
            "    * Dexterous Attacks. You can use your Dexterity modifier instead of your Strength modifier for the attack and damage rolls of your Unarmed Strikes and Monk weapons. In addition, when you use the Grapple or Shove option of your Unarmed Strike, you can use your Dexterity modifier instead of your Strength modifier to determine the save DC."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        bonus, dice = unarmed_strike(character)
        return [
            CombatEffect(
                name="Bonus Unarmed Strike",
                roll=EffectRoll.ATTACK,
                attack_bonus=bonus,
                damage=(CombatDamage(dice, DamageType.BLUDGEONING),),
                action_type=ActionType.BONUS_ACTION,
                notes=(
                    "While you're unarmed or wielding only Monk weapons, and"
                    " wear no armor or Shield.",
                ),
            )
        ]


class UnarmoredDefenseText(Feature):
    def __init__(self):
        super().__init__(name="Unarmored Defense", origin="Monk Level 1")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Base AC", "10 + Dexterity modifier + Wisdom modifier"),
                    ("Requirement", "You aren't wearing armor or wielding a Shield"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "While you aren't wearing armor or wielding a Shield, your base Armor Class equals 10 plus your Dexterity and Wisdom modifiers."
        return description


class UnarmoredDefense(Feature):
    def __init__(self):
        super().__init__(trigger=FeatureTrigger.PASSIVE)
        # "While you aren't wearing armor or wielding a Shield..."
        self._ac = MultiAbilityArmorClass(
            10,
            [Ability.DEXTERITY, Ability.WISDOM],
            allows_shield=False,
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._ac.apply(ledger_writer)


class MonksFocus(Feature):
    def __init__(self):
        super().__init__(
            name="Monk's Focus",
            origin="Monk Level 2",
            uses=FeatureUses(
                max_uses=LEVEL_TO_FOCUS_POINTS[20],
                regain_all=RegainedOn.SHORT_OR_LONG_REST,
                current_formula="Current amount: equal to your Monk level.",
                gained_at=levels_gained(
                    lambda level: LEVEL_TO_FOCUS_POINTS.get(level, 0), from_level=2
                ),
            ),
        )

    # No resource tiles: the pool is simply your Monk level, so a per-level
    # tile strip would be 19 tiles restating the boxes' current_formula.
    # Regaining is covered by the boxes' reset label, and the Focus Point
    # features themselves render below as extension blocks.
    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The Focus Point boxes are in the panel below.
        return [
            Paragraph(
                "Focus Points fuel your Monk features. You have a number of them equal to your Monk level."
            ),
            Facts((("Focus save DC", dc_formula(Ability.WISDOM)),)),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "Focus Point save DC: 8 plus your Wisdom modifier and Proficiency Bonus."

    def calculate_dc(self, character: CharacterView) -> int:
        return save_dc(
            character.get_wisdom_modifier(), character.get_proficiency_bonus()
        )

    def number_of_uses(self, character: CharacterView) -> int:
        monk_level = character.get_class_level(CharacterClass.MONK)
        return LEVEL_TO_FOCUS_POINTS.get(monk_level, 0)

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A pool of Focus Points: its extensions (Flurry of Blows, ...) are
        # the ways to spend them, each with rows of its own.
        return []


class FlurryOfBlows(Feature):
    def __init__(self):
        super().__init__(
            name="Flurry of Blows",
            origin="Monk Level 2",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Cost", "1 Focus Point"),
                    ("Effect", "Make two Unarmed Strikes"),
                    ("From Monk level 10", "Make three Unarmed Strikes instead"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        monk_level = character.get_class_level(CharacterClass.MONK)
        if monk_level < 10:
            return "You can expend 1 Focus Point to make two Unarmed Strikes as a Bonus Action."
        if monk_level <= MAX_LEVEL:
            return "You can expend 1 Focus Point to make three Unarmed Strikes as a Bonus Action."
        raise ValueError(f"Invalid monk level: {monk_level}")

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        bonus, dice = unarmed_strike(character)
        monk_level = character.get_class_level(CharacterClass.MONK)
        return [
            CombatEffect(
                roll=EffectRoll.ATTACK,
                attack_bonus=bonus,
                damage=(CombatDamage(dice, DamageType.BLUDGEONING),),
                instances=CombatInstances(3 if monk_level >= 10 else 2, noun="strike"),
            )
        ]


class PatientDefense(Feature):
    def __init__(self):
        super().__init__(
            name="Patient Defense",
            origin="Monk Level 2",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("No cost", "Take the Disengage action"),
                    ("1 Focus Point", "Take both the Disengage and Dodge actions"),
                    (
                        "From Monk level 10",
                        "When you spend the Focus Point, also gain Temporary Hit Points equal to two rolls of your Martial Arts die",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        monk_level = character.get_class_level(CharacterClass.MONK)
        if monk_level < 10:
            return "You can take the Disengage action as a Bonus Action. Alternatively, you can expend 1 Focus Point to take both the Disengage and the Dodge actions as a Bonus Action."
        if monk_level <= MAX_LEVEL:
            return "You can take the Disengage action as a Bonus Action. Alternatively, you can expend 1 Focus Point to take both the Disengage and the Dodge actions as a Bonus Action. When you expend a Focus Point to use Patient Defense, you gain a number of Temporary Hit Points equal to two rolls of your Martial Arts die."
        raise ValueError(f"Invalid monk level: {monk_level}")

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        monk_level = character.get_class_level(CharacterClass.MONK)
        # "two rolls of your Martial Arts die" (from Monk level 10).
        temp_hp = None
        if monk_level >= 10:
            temp_hp = CombatHitPoints(MARTIAL_ARTS_DIE.at(character) * 2)
        # The Dodge and Disengage actions' own badges (standard_actions.py);
        # Dodge first, as the form gives both its duration.
        return [
            CombatEffect(
                name="Patient Defense: Disengage",
                conditions=(disengage_condition(),),
                targets_self=True,
                spends_use=False,
            ),
            CombatEffect(
                name="Patient Defense: Disengage and Dodge",
                temp_hp=temp_hp,
                conditions=(dodge_condition(), disengage_condition()),
                targets_self=True,
            ),
        ]


class StepOfTheWind(Feature):
    def __init__(self):
        super().__init__(
            name="Step of the Wind",
            origin="Monk Level 2",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Move fast and slip away."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("No cost", "Take the Dash action"),
                    (
                        "1 Focus Point",
                        "Take both the Disengage and Dash actions, and your jump distance is doubled for the turn",
                    ),
                    (
                        "From Monk level 10",
                        "When you spend the Focus Point, a willing Large or smaller creature within 5 feet can move with you until the end of your turn, without provoking Opportunity Attacks",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        monk_level = character.get_class_level(CharacterClass.MONK)
        if monk_level < 10:
            return "You can take the Dash action as a Bonus Action. Alternatively, you can expend 1 Focus Point to take both the Disengage and Dash actions as a Bonus Action, and your jump distance is doubled for the turn."
        if monk_level <= MAX_LEVEL:
            return "You can take the Dash action as a Bonus Action. Alternatively, you can expend 1 Focus Point to take both the Disengage and Dash actions as a Bonus Action, and your jump distance is doubled for the turn. When you expend a Focus Point to use Step of the Wind, you can choose a willing creature within 5 feet of yourself that is Large or smaller. You move the creature with you until the end of your turn. The creature's movement doesn't provoke Opportunity Attacks."
        raise ValueError(f"Invalid monk level: {monk_level}")

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        monk_level = character.get_class_level(CharacterClass.MONK)
        notes = ["Your jump distance is doubled this turn."]
        if monk_level >= 10:
            notes.append(
                "A willing Large or smaller creature within 5 feet can move with"
                " you until the end of your turn, without provoking Opportunity"
                " Attacks."
            )
        # The Dash and Disengage actions' own badges (standard_actions.py).
        return [
            CombatEffect(
                name="Step of the Wind: Dash",
                conditions=(dash_condition(),),
                targets_self=True,
                spends_use=False,
            ),
            CombatEffect(
                name="Step of the Wind: Disengage and Dash",
                conditions=(disengage_condition(), dash_condition()),
                targets_self=True,
                notes=tuple(notes),
            ),
        ]


LEVEL_TO_UNARMORED_MOVEMENT_BONUS = {
    1: 0,
    2: 10,
    3: 10,
    4: 10,
    5: 10,
    6: 15,
    7: 15,
    8: 15,
    9: 15,
    10: 20,
    11: 20,
    12: 20,
    13: 20,
    14: 25,
    15: 25,
    16: 25,
    17: 25,
    18: 30,
    19: 30,
    20: 30,
}


class UnarmoredMovement(Feature):
    def __init__(self):
        super().__init__(
            name="Unarmored Movement",
            origin="Monk Level 2",
            trigger=FeatureTrigger.PASSIVE,
        )

    def apply(self, ledger_writer: LedgerWriter):
        # "...while you aren't wearing armor or wielding a Shield." A formula,
        # so the armor is checked once everything (armor included) has applied.
        def bonus(cs: CharacterView) -> int:
            if cs.is_wearing_armor or cs.is_wielding_shield:
                return 0
            monk_level = cs.get_class_level(CharacterClass.MONK)
            return LEVEL_TO_UNARMORED_MOVEMENT_BONUS.get(monk_level, 0)

        SpeedBonus(bonus).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Your Speed increases while you aren't wearing armor or wielding a Shield."
            ),
            Table(
                ("Monk level", "Speed bonus"),
                (
                    ("2", "+10 feet"),
                    ("6", "+15 feet"),
                    ("10", "+20 feet"),
                    ("14", "+25 feet"),
                    ("18", "+30 feet"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your speed increases by 10 feet while you aren't wearing armor or wielding a Shield. This bonus increases when you reach certain Monk levels, as shown on the Monk Features table."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class UncannyMetabolism(Feature):
    def __init__(self):
        super().__init__(
            name="Uncanny Metabolism",
            origin="Monk Level 2",
            usage_tags=["heal"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Facts(
                (
                    ("Trigger", "You roll Initiative"),
                    (
                        "Effect",
                        "Regain all expended Focus Points, and regain Monk level + one roll of your Martial Arts die Hit Points",
                    ),
                    ("Limit", "Once per Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you roll Initiative, you can regain all expended Focus Points. When you do so, roll your Martial Arts die, and regain a number of Hit Points equal to your Monk level plus the number rolled.\n"
            "Once you use this feature, you can't use it again until you finish a Long Rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        monk_level = character.get_class_level(CharacterClass.MONK)
        return [
            CombatEffect(
                healing=CombatHitPoints(MARTIAL_ARTS_DIE.at(character) + monk_level),
                targets_self=True,
                regains=(CombatRegain(MonksFocus().name),),
                # Asked as the fight starts, when there's anything to regain.
                trigger=CombatTrigger(TriggerEvent.ROLLS_INITIATIVE),
            )
        ]


class DeflectAttacks(Feature):
    def __init__(self):
        super().__init__(
            name="Deflect Attacks",
            origin="Monk Level 3",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["buff", "damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Blunt an attack that hits you, and if you stop it completely, send it back."
            ),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "An attack roll hits you and its damage includes Bludgeoning, Piercing or Slashing damage (any damage type from Monk level 13, Deflect Energy)",
                    ),
                    (
                        "Reduction",
                        "1d10 + Dexterity modifier + Monk level, off the attack's total damage",
                    ),
                )
            ),
            Option(
                "Redirect (damage reduced to 0)",
                (
                    Facts(
                        (
                            ("Cost", "1 Focus Point"),
                            (
                                "Target",
                                "A creature you can see within 5 feet (melee attack), or within 60 feet and not behind Total Cover (ranged attack)",
                            ),
                            (
                                "Save",
                                f"Dexterity save against your Focus save DC ({dc_formula(Ability.WISDOM)})",
                            ),
                            (
                                "Failed",
                                "Two rolls of your Martial Arts die + Dexterity modifier, of the attack's damage type",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        monk_level = character.get_class_level(CharacterClass.MONK)
        if monk_level < 13:
            description = (
                "When an attack roll hits you and its damage includes Bludgeoning, Piercing, or Slashing damage, you can take a Reaction to reduce the attack's total damage against you. The reduction equals 1d10 plus your Dexterity modifier and Monk level.\n"
                "If you reduce the damage to 0, you can expend 1 Focus Point to redirect some of the attack's force. If you do so, choose a creature you can see within 5 feet of yourself if the attack was a melee attack or a creature you can see within 60 feet of yourself that isn't behind Total Cover if the attack was a ranged attack. That creature must succeed on a Dexterity saving throw or take damage equal to two rolls of your Martial Arts die plus your Dexterity modifier. The damage is the same type dealt by the attack."
            )
            return description
        else:
            description = (
                "When an attack roll hits you and its damage includes Bludgeoning, Piercing, or Slashing damage, you can take a Reaction to reduce the attack's total damage against you. The reduction equals 1d10 plus your Dexterity modifier and Monk level.\n"
                "If you reduce the damage to 0, you can expend 1 Focus Point to redirect some of the attack's force. If you do so, choose a creature you can see within 5 feet of yourself if the attack was a melee attack or a creature you can see within 60 feet of yourself that isn't behind Total Cover if the attack was a ranged attack. That creature must succeed on a Dexterity saving throw or take damage equal to two rolls of your Martial Arts die plus your Dexterity modifier. The damage is the same type dealt by the attack.\n"
                "You can now use your Deflect Attacks feature against attacks that deal any damage type, not just Bludgeoning, Piercing, or Slashing."
            )
            return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        monk_level = character.get_class_level(CharacterClass.MONK)
        dexterity = character.get_dexterity_modifier()
        reduction = Dice(1, Die.D10) + dexterity + monk_level
        # Deflect Energy (Monk level 13) takes any damage type.
        if monk_level >= 13:
            types = tuple(DamageType)
            when = ""
        else:
            types = (DamageType.BLUDGEONING, DamageType.PIERCING, DamageType.SLASHING)
            when = "its damage includes Bludgeoning, Piercing or Slashing damage"
        return [
            CombatEffect(
                name="Deflect Attacks",
                spends_use=False,
                notes=(
                    "Nothing happens to the attacker. If it brings the damage to"
                    " 0, its redirect can follow (1 Focus Point).",
                ),
                # Asked as an attack roll hits the Monk, before the damage.
                trigger=CombatTrigger(TriggerEvent.HIT_BY, when=when),
                damage_reduction=reduction,
            ),
            CombatEffect(
                name="Deflect Attacks: redirect",
                roll=EffectRoll.SAVE,
                save_ability=Ability.DEXTERITY,
                damage=(
                    CombatDamage(
                        MARTIAL_ARTS_DIE.at(character) * 2 + dexterity,
                        None,
                        types,
                    ),
                ),
                notes=(
                    f"Only once Deflect Attacks ({reduction}) brings the attack's"
                    " damage to 0: one creature you can see within 5 feet (a melee"
                    " attack), or within 60 feet and not behind Total Cover (a"
                    " ranged one). The damage is the attack's type.",
                ),
            ),
        ]


class SlowFall(Feature):
    untriggered = "Falling isn't simulated."

    def __init__(self):
        super().__init__(
            name="Slow Fall",
            origin="Monk Level 4",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "You fall"),
                    (
                        "Effect",
                        "Reduce the falling damage you take by five times your Monk level",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can take a Reaction when you fall to reduce any damage you take from the fall by an amount equal to five times your Monk level."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It reduces its owner's own falling damage, dealt by hand.
        return []


class ExtraAttack(Feature):
    def __init__(self):
        super().__init__(name="Extra Attack", origin="Monk Level 5")

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack twice instead of once whenever you take the Attack
        # action on your turn."
        return 2

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Attack action", "Attack twice instead of once"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "You can attack twice instead of once whenever you take the Attack action on your turn."
        return description


class StunningStrike(Feature):
    def __init__(self):
        super().__init__(
            name="Stunning Strike",
            origin="Monk Level 5",
            activation=FeatureActivation(duration="Until Start of Next Turn"),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Stagger a creature you hit."),
            Facts(
                (
                    (
                        "Trigger",
                        "Once per turn, when you hit a creature with a Monk weapon or an Unarmed Strike",
                    ),
                    ("Cost", "1 Focus Point"),
                    (
                        "Save",
                        f"Constitution save against your Focus save DC ({dc_formula(Ability.WISDOM)})",
                    ),
                    ("Failed", "Stunned until the start of your next turn"),
                    (
                        "Succeeded",
                        "Its Speed is halved until the start of your next turn, and the next attack roll against it before then has Advantage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Once per turn when you hit a creature with a Monk weapon or an Unarmed Strike, you can expend 1 Focus Point to attempt a stunning strike. The target must make a Constitution saving throw. On a failed save, the target has the Stunned condition until the start of your next turn. On a successful save, the target's Speed is halved until the start of your next turn, and the next attack roll made against the target before then has Advantage."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # An extension of Monk's Focus: its save DC and its Focus Points.
        until_your_next_turn = (TurnEdge.START, TurnOf.SOURCE)
        return [
            CombatEffect(
                roll=EffectRoll.SAVE,
                save_ability=Ability.CONSTITUTION,
                conditions=(
                    CombatCondition(Condition.STUNNED, until=until_your_next_turn),
                ),
                trigger=CombatTrigger(
                    TriggerEvent.HIT,
                    attacks=AttackKind.MELEE,
                    once_per_turn=True,
                    when="it was a Monk weapon or an Unarmed Strike",
                ),
                notes=("On a successful save, pick Stunning Strike: saved instead.",),
            ),
            CombatEffect(
                name="Stunning Strike: saved",
                conditions=(
                    CombatCondition(
                        "Stunning Strike",
                        until=until_your_next_turn,
                        modifiers=(
                            Speed(multiplier=0.5),
                            AttacksAgainst(RollMode.ADVANTAGE, once=True),
                        ),
                    ),
                ),
                spends_use=False,
            ),
        ]


class EmpoweredStrikes(Feature):
    def __init__(self):
        super().__init__(name="Empowered Strikes", origin="Monk Level 6")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Unarmed Strike damage",
                        "Your choice of Force or its normal damage type",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Whenever you deal damage with your Unarmed Strike, it can deal your choice of Force damage or its normal damage type."
        return description


class Evasion(Feature):
    def __init__(self):
        super().__init__(name="Evasion", origin="Monk Level 7")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "An effect lets you make a Dexterity save to take only half damage",
                    ),
                    ("Succeeded", "No damage"),
                    ("Failed", "Half damage"),
                    (
                        "Exception",
                        "No benefit while you have the Incapacitated condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you're subjected to an effect that allows you to make a Dexterity saving throw to take only half damage, you instead take no damage if you succeed on the saving throw and only half damage if you fail.\n"
            "You don't benefit from this feature if you have the Incapacitated condition."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # Always on: counted in the saves the simulator rolls (plan step 9.5).
        return (EvasionModifier(),)

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Nothing to pick: it changes its owner's saves (combat_modifiers).
        return []


class AcrobaticMovement(Feature):
    def __init__(self):
        super().__init__(
            name="Acrobatic Movement", origin="Monk Level 9", usage_tags=["utility"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Movement",
                        "Move along vertical surfaces and across liquids on your turn without falling during the movement",
                    ),
                    ("Requirement", "You aren't wearing armor or wielding a Shield"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "While you aren't wearing armor or wielding a Shield, you gain the ability to move along vertical surfaces and across liquids on your turn without falling during the movement."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class HeightenedFocus(Feature):
    def __init__(self):
        super().__init__(name="Heightened Focus", origin="Monk Level 10")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your Focus Point options grow stronger."),
            Facts(
                (
                    (
                        "Flurry of Blows",
                        "Spend 1 Focus Point to make three Unarmed Strikes instead of two",
                    ),
                    (
                        "Patient Defense",
                        "When you spend a Focus Point on it, gain Temporary Hit Points equal to two rolls of your Martial Arts die",
                    ),
                    (
                        "Step of the Wind",
                        "When you spend a Focus Point on it, bring a willing Large or smaller creature within 5 feet along until the end of your turn; its movement doesn't provoke Opportunity Attacks",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Flurry of Blows, Patient Defense, and Step of the Wind gain the following benefits.\n"
            "Flurry of Blows. You can expend 1 Focus Point to use Flurry of Blows and make three Unarmed Strikes with it instead of two.\n"
            "Patient Defense. When you expend a Focus Point to use Patient Defense, you gain a number of Temporary Hit Points equal to two rolls of your Martial Arts die.\n"
            "Step of the Wind. When you expend a Focus Point to use Step of the Wind, you can choose a willing creature within 5 feet of yourself that is Large or smaller. You move the creature with you until the end of your turn. The creature's movement doesn't provoke Opportunity Attacks."
        )
        return description


class SelfRestoration(Feature):
    def __init__(self):
        super().__init__(
            name="Self-Restoration", origin="Monk Level 10", usage_tags=["heal"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "End of each of your turns",
                        "Remove one of these conditions from yourself: Charmed, Frightened or Poisoned",
                    ),
                    (
                        "Food and drink",
                        "Going without them doesn't give you levels of Exhaustion",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Through sheer force of will, you can remove one of the following conditions from yourself at the end of each of your turns: Charmed, Frightened, or Poisoned.\n"
            "In addition, forgoing food and drink doesn't give you levels of Exhaustion."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class DeflectEnergy(Feature):
    def __init__(self):
        super().__init__(name="Deflect Energy", origin="Monk Level 13")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Deflect Attacks",
                        "Works against attacks of any damage type, not just Bludgeoning, Piercing or Slashing",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can now use your Deflect Attacks feature against attacks that deal any damage type, not just Bludgeoning, Piercing, or Slashing."
        return description


class DisciplinedSurvivorSavingThrows(Feature):
    def __init__(self):
        super().__init__(
            name="Disciplined Survivor",
            origin="Monk Level 14",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._proficiencies = SavingThrowProficiency(
            [
                Ability.STRENGTH,
                Ability.DEXTERITY,
                Ability.CONSTITUTION,
                Ability.INTELLIGENCE,
                Ability.WISDOM,
                Ability.CHARISMA,
            ]
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._proficiencies.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Proficiency", "All saving throws"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "Your physical and mental discipline grant you proficiency in all saving throws.\n"
        return description


class DisciplinedSurvivorMartialFocus(Feature):
    def __init__(self):
        super().__init__(
            name="Disciplined Survivor", origin="Monk Level 14", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You fail a saving throw"),
                    ("Cost", "1 Focus Point"),
                    ("Effect", "Reroll the save; you must use the new roll"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Whenever you make a saving throw and fail, you can expend 1 Focus Point to reroll it, and you must use the new roll."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class PerfectFocus(Feature):
    def __init__(self):
        super().__init__(name="Perfect Focus", origin="Monk Level 15")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You roll Initiative and don't use Uncanny Metabolism",
                    ),
                    (
                        "Effect",
                        "If you have 3 or fewer Focus Points, regain expended ones until you have 4",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you roll Initiative and don't use Uncanny Metabolism, you regain expended Focus Points until you have 4 if you have 3 or fewer."
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.INITIATIVE_ROLL

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        return [
            CombatEffect(
                targets_self=True,
                spends_use=False,  # an extension's uses are its parent's
                regains=(CombatRegain(MonksFocus().name, up_to=4),),
                notes=(
                    "Not with Uncanny Metabolism, which regains every Focus"
                    " Point anyway.",
                ),
                # It happens as the fight starts, costing nothing.
                trigger=CombatTrigger(TriggerEvent.ROLLS_INITIATIVE, optional=False),
            )
        ]


class SuperiorDefense(Feature):
    def __init__(self):
        super().__init__(
            name="Superior Defense",
            origin="Monk Level 18",
            activation=FeatureActivation(
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until Incapacitated"
                )
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("When", "At the start of your turn"),
                    ("Cost", "3 Focus Points"),
                    (
                        "Duration",
                        "1 minute, or until you have the Incapacitated condition",
                    ),
                    ("Effect", "Resistance to all damage except Force damage"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "At the start of your turn, you can expend 3 Focus Points to bolster yourself against harm for 1 minute or until you have the Incapacitated condition. During that time, you have Resistance to all damage except Force damage."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class BodyAndMind(Feature):
    def __init__(self):
        super().__init__(
            name="Body and Mind", origin="Monk Level 20", trigger=FeatureTrigger.PASSIVE
        )
        self._bonuses = AbilityScoreBonus(
            [
                (Ability.DEXTERITY, 4),
                (Ability.WISDOM, 4),
            ],
            total=8,
            max_score=25,
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._bonuses.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You have developed your body and mind to new heights."),
            Facts(
                (
                    ("Dexterity", "+4 (maximum 25)"),
                    ("Wisdom", "+4 (maximum 25)"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You have developed your body and mind to new heights. Your Dexterity and Wisdom scores increase by 4, to a maximum of 25."
        return description
