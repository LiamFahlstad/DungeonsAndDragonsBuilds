from rules.classes import CharacterClass
from rules.dice import DiceRollCondition
from rules.armor import ArmorType
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureTrigger,
)
from engine.features.improvements import (
    AbilityScoreBonus,
    InitiativeRollCondition,
    MultiAbilityArmorClass,
    SavingThrowAdvantage,
    SkillProficiencyChoice,
    SpeedBonus,
)
from rules.abilities import Ability, Skill
from rules.conditions import Condition
from rules.damage import DamageType
from combat_effects.combat_effect import CombatCondition, CombatEffect, CombatRegain
from combat_effects.triggers import CombatTrigger, TriggerEvent
from combat_effects.modifiers import (
    D20Mode,
    D20Test,
    Modifier,
    Note,
    Resistance,
    RollMode,
)
from engine.ledger.ledger_writer import LedgerWriter
from engine.features.feature_text import (
    compress_level_progression,
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
)
from rules.numbers import ALL_LEVELS
from engine.character.view import CharacterView


class Rage(Feature):
    def __init__(self):
        super().__init__(
            name="Rage",
            origin="Barbarian Level 1",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration="Until End of Your Next Turn",
            ),
            usage_tags=["buff"],
            uses=FeatureUses(
                max_uses=6,
                regain_some=(1, RegainedOn.SHORT_REST),
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: determined by your Barbarian level — 2 uses at levels 1-2, 3 at 3-5, 4 at 6-11, 5 at 12-16, 6 at 17-20.",
                gained_at=[1, 1, 3, 6, 12, 17],
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses, their recharge and the Rage Damage bonus are in the panel below.
        return [
            Paragraph("Unleash a primal Rage for extraordinary might and resilience."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Requirement", "You aren't wearing Heavy armor"),
                    (
                        "Duration",
                        "Until the end of your next turn; keep it going for up to 10 minutes",
                    ),
                )
            ),
            Option(
                "While raging",
                (
                    Facts(
                        (
                            ("Resistance", "Bludgeoning, Piercing and Slashing damage"),
                            (
                                "Rage Damage",
                                "When an attack using Strength (with a weapon or an Unarmed Strike) deals damage, add your Rage Damage bonus (see Scaling below)",
                            ),
                            (
                                "Strength",
                                "Advantage on Strength checks and Strength saving throws",
                            ),
                            (
                                "Limits",
                                "You can't maintain Concentration and you can't cast spells",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Keeping it going",
                (
                    Facts(
                        (
                            (
                                "Extend",
                                "On your turn, do one of: make an attack roll against an enemy, force an enemy to make a saving throw, or take a Bonus Action to extend it. Each extension lasts until the end of your next turn.",
                            ),
                            (
                                "Ends early",
                                "You don Heavy armor or have the Incapacitated condition",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can imbue yourself with a primal power called Rage, a force that grants you extraordinary might and resilience.\n"
            "    * Casting Time: Bonus Action\n"
            "    * Condition: Not wearing Heavy armor\n"
            f"    * Number of usages: You can enter your Rage the number of times shown for your Barbarian level in the Rages column of the Barbarian Features table: 2 at levels 1-2, 3 at 3-5, 4 at 6-11, 5 at 12-16, 6 at 17-20 (currently {self.number_of_uses(character)}).\n"
            "    * Regaining: You regain one expended use when you finish a Short Rest, and you regain all expended uses when you finish a Long Rest.\n"
            "    * While active, your Rage follows the rules below.\n"
            "        - Damage Resistance: You have Resistance to Bludgeoning, Piercing, and Slashing damage.\n"
            "        - Rage Damage: When you make an attack using Strength—with either a weapon or an Unarmed Strike—and deal damage to the target, you gain a bonus to the damage, as shown in the Rage Damage column of the Barbarian Features table.\n"
            "        - Strength Advantage: You have Advantage on Strength checks and Strength saving throws.\n"
            "        - No Concentration or Spells: You can't maintain Concentration, and you can't cast spells.\n"
            "        - Duration: The Rage lasts until the end of your next turn, and it ends early if you don Heavy armor or have the Incapacitated condition. If your Rage is still active on your next turn, you can extend the Rage for another round by doing one of the following:\n"
            "            > Make an attack roll against an enemy.\n"
            "            > Force an enemy to make a saving throw.\n"
            "            > Take a Bonus Action to extend your Rage.\n"
            "Each time the Rage is extended, it lasts until the end of your next turn. You can maintain a Rage for up to 10 minutes."
        )
        return description

    def get_resource_tiles(
        self, character: CharacterView
    ) -> list[tuple[str, list[tuple[str, str]]]]:
        rage_damage_by_level = {
            level: f"+{get_rage_damage_bonus(level)}" for level in ALL_LEVELS
        }
        damage_steps = [
            (f"Lv {level_range}", value)
            for level_range, value in compress_level_progression(rage_damage_by_level)
        ]
        return [("Rage Damage", damage_steps)]

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST

    def number_of_uses(self, character: CharacterView) -> int:
        barbarian_level = character.get_class_level(CharacterClass.BARBARIAN)
        if barbarian_level >= 17:
            return 6
        elif barbarian_level >= 12:
            return 5
        elif barbarian_level >= 6:
            return 4
        elif barbarian_level >= 3:
            return 3
        else:
            return 2

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        barbarian_level = character.get_class_level(CharacterClass.BARBARIAN)
        bonus = get_rage_damage_bonus(barbarian_level)
        return [
            CombatEffect(
                conditions=(
                    CombatCondition(
                        "Rage",
                        duration_seconds=10 * 60,
                        modifiers=(
                            Resistance(
                                (
                                    DamageType.BLUDGEONING,
                                    DamageType.PIERCING,
                                    DamageType.SLASHING,
                                )
                            ),
                            D20Mode(
                                (D20Test.ABILITY_CHECK, D20Test.SAVING_THROW),
                                RollMode.ADVANTAGE,
                                (Ability.STRENGTH,),
                            ),
                            Note(
                                f"+{bonus} damage on attacks using Strength"
                                " (Rage Damage)"
                            ),
                            Note("Can't maintain Concentration or cast spells"),
                        ),
                    ),
                ),
                targets_self=True,
                notes=(
                    "It lasts until the end of your next turn; take it off then unless you attacked an enemy,"
                    " forced an enemy to save or took a Bonus Action to extend it."
                    " It ends early if you don Heavy armor or are Incapacitated.",
                ),
            )
        ]


class UnarmoredDefenseText(Feature):
    def __init__(self):
        super().__init__(
            name="Unarmored Defense",
            origin="Barbarian Level 1",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Base AC", "10 + Dexterity modifier + Constitution modifier"),
                    ("Requirement", "You aren't wearing any armor"),
                    ("Shield", "Allowed; you still gain this benefit"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "While you aren't wearing any armor, your base Armor Class equals 10 plus your Dexterity and Constitution modifiers. You can use a Shield and still gain this benefit."
        return description


class UnarmoredDefense(Feature):
    def __init__(self):
        super().__init__(
            usage_tags=["buff"],
            name="Unarmored Defense",
            origin="Barbarian Level 1",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._ac = MultiAbilityArmorClass(10, [Ability.DEXTERITY, Ability.CONSTITUTION])

    def apply(self, ledger_writer: LedgerWriter):
        self._ac.apply(ledger_writer)


class WeaponMastery(Feature):
    def __init__(self):
        super().__init__(
            name="Weapon Mastery",
            origin="Barbarian Level 1",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Use the mastery properties of your chosen kinds of Simple or Martial Melee weapons, such as Greataxes and Handaxes."
            ),
            Facts(
                (
                    (
                        "Changing a choice",
                        "When you finish a Long Rest, practice weapon drills to swap one kind",
                    ),
                )
            ),
            Table(
                ("Barbarian level", "Weapon kinds"),
                (("1", "2"), ("4", "3"), ("10", "4")),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your training with weapons allows you to use the mastery properties of two kinds of Simple or Martial Melee weapons of your choice, such as Greataxes and Handaxes. Whenever you finish a Long Rest, you can practice weapon drills and change one of those weapon choices.\n"
            "When you reach certain Barbarian levels, you gain the ability to use the mastery properties of more kinds of weapons, as shown in the Weapon Mastery column of the Barbarian Features table."
        )
        return description


class DangerSenseText(Feature):
    def __init__(self):
        super().__init__(
            usage_tags=["buff"],
            name="Danger Sense",
            origin="Barbarian Level 2",
            trigger=FeatureTrigger.PASSIVE,
        )

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # "Advantage on Dexterity saving throws unless you have the Incapacitated
        # condition." (DangerSense gives it on the sheet, which the fight doesn't read.)
        return (
            D20Mode(
                (D20Test.SAVING_THROW,),
                RollMode.ADVANTAGE,
                (Ability.DEXTERITY,),
                unless_conditions=(Condition.INCAPACITATED,),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "An uncanny sense of when things aren't as they should be gives you an edge when you dodge perils."
            ),
            Facts(
                (
                    ("Advantage", "On Dexterity saving throws"),
                    ("Exception", "Not while you have the Incapacitated condition"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain an uncanny sense of when things aren't as they should be, giving you an edge when you dodge perils. You have Advantage on Dexterity saving throws unless you have the Incapacitated condition."
        return description


class DangerSense(Feature):
    def __init__(self):
        super().__init__(trigger=FeatureTrigger.PASSIVE, usage_tags=["buff"])
        self._advantage = SavingThrowAdvantage([Ability.DEXTERITY])

    def apply(self, ledger_writer: LedgerWriter):
        self._advantage.apply(ledger_writer)


class RecklessAttack(Feature):
    def __init__(self):
        super().__init__(
            name="Reckless Attack",
            origin="Barbarian Level 2",
            activation=FeatureActivation(
                action_type=ActionType.NO_ACTION,
                duration="Until Start of Your Next Turn",
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You make your first attack roll on your turn"),
                    (
                        "Benefit",
                        "Advantage on attack rolls using Strength until the start of your next turn",
                    ),
                    (
                        "Drawback",
                        "Attack rolls against you have Advantage until the start of your next turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can throw aside all concern for defense to attack with increased ferocity. When you make your first attack roll on your turn, you can decide to attack recklessly. Doing so gives you Advantage on attack rolls using Strength until the start of your next turn, but attack rolls against you have Advantage during that time."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class PrimalKnowledgeSkillProficiency(Feature):
    SKILL_POOL = [
        Skill.ANIMAL_HANDLING,
        Skill.ATHLETICS,
        Skill.INTIMIDATION,
        Skill.NATURE,
        Skill.PERCEPTION,
        Skill.SURVIVAL,
    ]

    def __init__(self, skill: Skill):
        super().__init__(
            name="Primal Knowledge",
            origin="Barbarian Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._proficiency = SkillProficiencyChoice(
            [skill],
            self.SKILL_POOL,
            count=1,
            error_prefix="Invalid skill for Primal Knowledge",
        )

    def apply(self, ledger_writer: LedgerWriter):
        # Only the proficiency is permanent. Making Acrobatics, Intimidation,
        # Perception, Stealth or Survival checks with Strength is a
        # while-raging option (see PrimalKnowledge), so the sheet keeps each
        # skill's normal ability.
        self._proficiency.apply(ledger_writer)


class PrimalKnowledge(Feature):
    def __init__(self):
        super().__init__(
            usage_tags=["buff"],
            name="Primal Knowledge",
            origin="Barbarian Level 3",
            activation=FeatureActivation(action_type=ActionType.NO_ACTION),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Requirement", "Your Rage is active"),
                    (
                        "Effect",
                        "Make a check with one of these skills as a Strength check, even if it normally uses another ability",
                    ),
                    (
                        "Skills",
                        "Acrobatics, Intimidation, Perception, Stealth and Survival",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "In addition, while your Rage is active, you can channel primal power when you attempt certain tasks; whenever you make an ability check using one of the following skills, you can make it as a Strength check even if it normally uses a different ability: Acrobatics, Intimidation, Perception, Stealth, or Survival. When you use this ability, your Strength represents primal power coursing through you, honing your agility, bearing, and senses."
        return description


class ExtraAttack(Feature):
    def __init__(self):
        super().__init__(name="Extra Attack", origin="Barbarian Level 5")

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack twice instead of once whenever you take the Attack
        # action on your turn."
        return 2

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Attack action", "Attack twice instead of once"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "You can attack twice instead of once whenever you take the Attack action on your turn."
        return description


class FastMovement(Feature):
    def __init__(self):
        super().__init__(
            name="Fast Movement", origin="Barbarian Level 5", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Speed", "+10 feet"),
                    ("Requirement", "You aren't wearing Heavy armor"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your speed increases by 10 feet while you aren't wearing Heavy armor."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class FastMovementBonus(Feature):
    """Mechanical half of Fast Movement, kept separate from the descriptive
    FastMovement extension (shown on Unarmored Defense's card) as a stat-only
    feature of its own, skipped on condensed sheets."""

    def __init__(self):
        super().__init__(trigger=FeatureTrigger.PASSIVE, usage_tags=["buff"])

    def apply(self, ledger_writer: LedgerWriter):
        # "...while you aren't wearing Heavy armor." A formula, so the armor
        # is checked once everything (armor included) has applied.
        SpeedBonus(
            lambda cs: (0 if cs.worn_armor_type == ArmorType.HEAVY else 10)
        ).apply(ledger_writer)


class FeralInstinct(Feature):
    def __init__(self):
        super().__init__(
            name="Feral Instinct",
            origin="Barbarian Level 7",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def apply(self, ledger_writer: LedgerWriter):
        InitiativeRollCondition(DiceRollCondition.ADVANTAGE).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Advantage", "On Initiative rolls"),))]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your instincts are so honed that you have Advantage on Initiative rolls."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class InstinctivePounce(Feature):
    def __init__(self):
        super().__init__(
            name="Instinctive Pounce", origin="Barbarian Level 7", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You take the Bonus Action to enter your Rage"),
                    (
                        "Effect",
                        "As part of that Bonus Action, move up to half your Speed",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "As part of the Bonus Action you take to enter your Rage, you can move up to half your Speed."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class BrutalStrike(Feature):
    def __init__(self):
        super().__init__(
            name="Brutal Strike",
            origin="Barbarian Level 9",
            usage_tags=["damage", "control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Trade Reckless Attack's Advantage for a harder, more punishing hit."
            ),
            Facts(
                (
                    ("Trigger", "You use Reckless Attack"),
                    (
                        "Cost",
                        "Forgo Advantage on one Strength-based attack roll of your choice on your turn. That roll mustn't have Disadvantage.",
                    ),
                    (
                        "On a hit",
                        "The target takes an extra 1d10 damage of the weapon's or Unarmed Strike's type, and you cause one effect below",
                    ),
                )
            ),
            Option(
                "Effects (choose one)",
                (
                    Facts(
                        (
                            (
                                "Forceful Blow",
                                "The target is pushed 15 feet straight away from you. You can then move up to half your Speed straight toward it without provoking Opportunity Attacks.",
                            ),
                            (
                                "Hamstring Blow",
                                "The target's Speed is reduced by 15 feet until the start of your next turn. Only the most recent Hamstring Blow affects a target.",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "If you use Reckless Attack, you can forgo any Advantage on one Strength-based attack roll of your choice on your turn. The chosen attack roll mustn't have Disadvantage. If the chosen attack roll hits, the target takes an extra 1d10 damage of the same type dealt by the weapon or Unarmed Strike, and you can cause one Brutal Strike effect of your choice.\n"
            "You have the following effect options.\n"
            "    * Forceful Blow. The target is pushed 15 feet straight away from you. You can then move up to half your Speed straight toward the target without provoking Opportunity Attacks.\n"
            "    * Hamstring Blow. The target’s Speed is reduced by 15 feet until the start of your next turn. A target can be affected by only one Hamstring Blow at a time— the most recent one."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class RelentlessRage(Feature):
    def __init__(self):
        super().__init__(
            name="Relentless Rage", origin="Barbarian Level 11", usage_tags=["heal"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Keep fighting despite grievous wounds."),
            Facts(
                (
                    (
                        "Trigger",
                        "You drop to 0 Hit Points while your Rage is active and don't die outright",
                    ),
                    ("Save", "DC 10 Constitution saving throw"),
                    (
                        "Succeeded",
                        "Your Hit Points instead change to twice your Barbarian level",
                    ),
                    (
                        "Repeated use",
                        "The DC increases by 5 each time after the first, and resets to 10 when you finish a Short or Long Rest",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Rage can keep you fighting despite grievous wounds. If you drop to 0 Hit Points while your Rage is active and don't die outright, you can make a DC 10 Constitution saving throw. If you succeed, your Hit Points instead change to a number equal to twice your Barbarian level.\n"
            "Each time you use this feature after the first, the DC increases by 5. When you finish a Short or Long Rest, the DC resets to 10."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        level = character.get_class_level(CharacterClass.BARBARIAN)
        # The save is the GM's to roll: its DC grows with each use since a
        # rest, which nothing here counts.
        return [
            CombatEffect(
                targets_self=True,
                trigger=CombatTrigger(
                    TriggerEvent.DROPS_TO_ZERO,
                    when=(
                        "you succeed on a DC 10 Constitution saving throw (5"
                        " higher for each use since your last Short or Long"
                        " Rest)"
                    ),
                ),
                needs_conditions=("Rage",),
                drops_to=2 * level,
            )
        ]


class ImprovedBrutalStrikeLevel13(Feature):
    def __init__(self):
        super().__init__(
            name="Improved Brutal Strike 1",
            origin="Barbarian Level 13",
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Two new effects join your Brutal Strike options."),
            Facts(
                (
                    (
                        "Staggering Blow",
                        "The target has Disadvantage on the next saving throw it makes, and it can't make Opportunity Attacks until the start of your next turn",
                    ),
                    (
                        "Sundering Blow",
                        "Before the start of your next turn, the next attack roll another creature makes against the target gains a +5 bonus. An attack roll gains only one Sundering Blow bonus.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You have honed new ways to attack furiously. The following effects are now among your Brutal Strike options.\n"
            "Staggering Blow. The target has Disadvantage on the next saving throw it makes, and it can’t make Opportunity Attacks until the start of your next turn.\n"
            "Sundering Blow. Before the start of your next turn, the next attack roll made by another creature against the target gains a +5 bonus to the roll. An attack roll can gain only one Sundering Blow bonus."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class PersistentRage(Feature):
    def __init__(self):
        super().__init__(name="Persistent Rage", origin="Barbarian Level 15")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Option(
                "Regain Rage",
                (
                    Facts(
                        (
                            ("Trigger", "You roll Initiative"),
                            ("Effect", "Regain all expended uses of Rage"),
                            ("Limit", "Once per Long Rest"),
                        )
                    ),
                ),
            ),
            Option(
                "Unending Rage",
                (
                    Facts(
                        (
                            (
                                "Duration",
                                "Your Rage lasts 10 minutes without needing to be extended",
                            ),
                            (
                                "Ends early",
                                "You have the Unconscious condition (not just Incapacitated) or don Heavy armor",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you roll Initiative, you can regain all expended uses of Rage. After you regain uses of Rage in this way, you can’t do so again until you finish a Long Rest.\n"
            "In addition, your Rage is so fierce that it now lasts for 10 minutes without you needing to do anything to extend it from round to round. Your Rage ends early if you have the Unconscious condition (not just the Incapacitated condition) or don Heavy armor."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.INITIATIVE_ROLL

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Unending Rage only makes Rage last: nothing to apply.
        return [
            CombatEffect(
                name="Persistent Rage: regain Rage",
                targets_self=True,
                spends_use=False,  # an extension's uses are its parent's
                regains=(CombatRegain(Rage().name),),
                notes=(
                    "Once per Long Rest, which isn't counted here: skip it once"
                    " it's used.",
                ),
                trigger=CombatTrigger(TriggerEvent.ROLLS_INITIATIVE),
            )
        ]

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class ImprovedBrutalStrikeLevel17(Feature):
    def __init__(self):
        super().__init__(
            name="Improved Brutal Strike 2",
            origin="Barbarian Level 17",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Extra damage", "2d10 instead of 1d10"),
                    (
                        "Effects",
                        "Cause two different Brutal Strike effects instead of one",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The extra damage of your Brutal Strike increases to 2d10. In addition, you can use two different Brutal Strike effects whenever you use your Brutal Strike feature."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class IndomitableMight(Feature):
    def __init__(self):
        super().__init__(
            name="Indomitable Might", origin="Barbarian Level 18", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Applies to", "Strength checks and Strength saving throws"),
                    (
                        "Effect",
                        "If your total is less than your Strength score, use the score in place of the total",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "If your total for a Strength check or Strength saving throw is less than your Strength score, you can use that score in place of the total."
        return description


class PrimalChampion(Feature):
    def __init__(self):
        super().__init__(
            name="Primal Champion",
            origin="Barbarian Level 20",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._bonuses = AbilityScoreBonus(
            [
                (Ability.STRENGTH, 4),
                (Ability.CONSTITUTION, 4),
            ],
            total=8,
            max_score=25,
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._bonuses.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You embody primal power."),
            Facts(
                (
                    ("Strength", "+4 (maximum 25)"),
                    ("Constitution", "+4 (maximum 25)"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You embody primal power. Your Strength and Constitution scores increase by 4, to a maximum of 25."
        return description


def get_rage_damage_bonus(barbarian_level: int) -> int:
    if barbarian_level <= 8:
        return 2
    if barbarian_level <= 15:
        return 3
    return 4
