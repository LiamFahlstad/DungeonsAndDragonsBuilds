import attr

from engine.features.feature import (
    RegainedOn,
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    FeatureDice,
    FeatureTrigger,
)
from engine.features.improvements import (
    GrantLanguage,
    SavingThrowProficiencyChoice,
    SkillExpertiseChoice,
)
from rules.abilities import Ability, Skill
from rules.damage import DamageType
from rules.creatures import Language
from rules.classes import CharacterClass
from combat_effects.combat_effect import (
    HALF_DAMAGE,
    CombatDamage,
    CombatEffect,
    CombatCondition,
    TurnEdge,
    TurnOf,
)
from combat_effects.modifiers import (
    AttackKind,
    Modifier,
    Evasion as EvasionModifier,
    D20Mode,
    D20Test,
    RollMode,
    Speed,
)
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from combat_effects.standard_action_effects import dash, disengage, hide
from combat_effects.standard_action import StandardAction
from rules.dice import Dice, Die
from rules.numbers import save_dc


class Expertise(Feature):
    def __init__(self, skill_1: Skill, skill_2: Skill):
        super().__init__(
            name="Expertise", origin="Rogue Level 1", trigger=FeatureTrigger.PASSIVE
        )
        self._choice = SkillExpertiseChoice(
            [skill_1, skill_2], list(Skill), count=2, error_prefix="Rogue Expertise"
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        skill_names = " and ".join(skill.value for skill in self._choice.skills)
        return [
            Facts(
                (
                    ("Expertise", skill_names),
                    (
                        "Effect",
                        "Add double your Proficiency Bonus to ability checks using these skills",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        skill_names = " and ".join(skill.value for skill in self._choice.skills)
        description = f"You have Expertise in {skill_names}. When you make an ability check using one of these skills, you add double your Proficiency Bonus to the ability check instead of adding your Proficiency Bonus once."
        return description


SNEAK_ATTACK_DICE = FeatureDice.from_function(
    "Sneak Attack Damage",
    lambda level: Dice((level + 1) // 2, Die.D6),
    scales_with=CharacterClass.ROGUE,
)


class SneakAttack(Feature):
    def __init__(self):
        super().__init__(
            name="Sneak Attack",
            origin="Rogue Level 1",
            trigger=FeatureTrigger.ON_HIT,
            usage_tags=["damage"],
            dice=SNEAK_ATTACK_DICE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The Sneak Attack dice are in the panel below.
        return [
            Paragraph("Once per turn, exploit a foe's distraction for extra damage."),
            Facts(
                (
                    (
                        "Frequency",
                        "Once per turn, on one creature you hit with an attack roll",
                    ),
                    ("Weapon", "A Finesse or a Ranged weapon"),
                    (
                        "Condition",
                        "You have Advantage on the roll, or an ally without the Incapacitated condition is within 5 feet of the target and you don't have Disadvantage",
                    ),
                    (
                        "Damage",
                        "Your Sneak Attack dice (see Dice below), of the weapon's damage type",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You know how to strike subtly and exploit a foe's distraction. Once per turn you can deal an extra 1d6 damage to one creature you hit with an attack roll if you have Advantage on the roll and the attack uses a Finesse or a Ranged weapon. The extra damage's type is the same as the weapon's type.\n"
            "You don't need Advantage on the attack roll if at least one of your allies is within 5 feet of the target, the ally doesn't have the Incapacitated condition and you don't have Disadvantage on the attack roll.\n"
            "The extra damage increases as you gain Rogue levels, as shown in the Sneak Attack column of the Rogue Features table."
        )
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
                damage=(
                    CombatDamage(SNEAK_ATTACK_DICE.at(character), None, weapon_types),
                ),
                # "Once per turn, you can deal an extra 1d6 damage to one
                # creature you hit with an attack roll if you have Advantage on
                # the roll and the attack uses a Finesse or a Ranged weapon",
                # or an ally of yours is within 5 feet of it: asked as a weapon
                # hits, its dice doubled by a Critical Hit.
                trigger=CombatTrigger(
                    TriggerEvent.HIT,
                    attacks=AttackKind.WEAPON,
                    once_per_turn=True,
                    when=(
                        "the attack used a Finesse or a Ranged weapon, and you had"
                        " Advantage on it, or an ally of yours without the"
                        " Incapacitated condition was within 5 feet of the target"
                        " and you didn't have Disadvantage"
                    ),
                ),
                notes=(
                    "The damage is the weapon's type. Picked by hand after a"
                    " Critical Hit, roll the dice twice.",
                ),
            )
        ]


class ThievesCant(Feature):
    def __init__(self):
        super().__init__(
            name="Thieves' Cant", origin="Rogue Level 1", trigger=FeatureTrigger.PASSIVE
        )
        # Only the fixed Thieves' Cant grant is wired; the "one other
        # language of your choice" half is a player choice not recorded
        # anywhere in this class.
        self._language = GrantLanguage(Language.THIEVES_CANT)

    def apply(self, ledger_writer: LedgerWriter):
        self._language.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "You picked up various languages in the communities where you plied your roguish talents."
            ),
            Facts(
                (
                    (
                        "Languages",
                        "Thieves' Cant, plus one other of your choice from the language tables in Chapter 2",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You picked up various languages in the communities where you plied your roguish talents. You know Thieves' Cant and one other language of your choice, which you choose from the language tables in Chapter 2."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Languages.
        return []


class WeaponMastery(Feature):
    def __init__(self):
        super().__init__(
            name="Weapon Mastery",
            origin="Rogue Level 1",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Mastery",
                        "Use the mastery properties of two kinds of weapons you're proficient with (e.g. Daggers and Shortbows)",
                    ),
                    (
                        "Long Rest",
                        "Change the kinds of weapons you chose (e.g. to Scimitars and Shortswords)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your training with weapons allows you to use the mastery properties of two kinds of weapons of your choice with which you have proficiency, such as Daggers and Shortbows.\n"
            "Whenever you finish a Long Rest, you can change the kinds of weapons you chose. For example, you could switch to using the mastery properties of Scimitars and Shortswords."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Mastery properties ride on weapon attacks, which are weapon rows.
        return []


class CunningAction(Feature):
    def __init__(self):
        super().__init__(
            usage_tags=["buff"],
            name="Cunning Action",
            origin="Rogue Level 2",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action, on your turn"),
                    ("Options", "Take the Dash, Disengage or Hide action"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your quick thinking and agility allow you to move and act quickly. On your turn, you can take one of the following actions as a Bonus Action: Dash, Disengage, or Hide."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The Dash, Disengage and Hide actions (standard_actions.py), as this
        # feature's Bonus Action.
        return [
            attr.evolve(action(ActionType.BONUS_ACTION), name=f"Cunning Action: {name}")
            for name, action in (
                (StandardAction.DASH, dash),
                (StandardAction.DISENGAGE, disengage),
                (StandardAction.HIDE, hide),
            )
        ]


class SteadyAim(Feature):
    def __init__(self):
        super().__init__(
            name="Steady Aim",
            origin="Rogue Level 3",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Requirement", "You haven't moved this turn"),
                    ("Effect", "Advantage on your next attack roll this turn"),
                    ("Cost", "Your Speed is 0 until the end of the turn"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "As a Bonus Action, you give yourself Advantage on your next attack roll on your current turn. You can use this feature only if you haven't moved during this turn, and after you use it, your Speed is 0 until the end of the current turn."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        return [
            CombatEffect(
                conditions=(
                    CombatCondition(
                        "Steady Aim",
                        until=(TurnEdge.END, TurnOf.CURRENT),
                        modifiers=(
                            D20Mode(
                                (D20Test.ATTACK_ROLL,),
                                RollMode.ADVANTAGE,
                                when="it's its next attack roll this turn",
                            ),
                            Speed(set_to=0),
                        ),
                    ),
                ),
                targets_self=True,
                notes=("Only if you haven't moved this turn.",),
            )
        ]


class CunningStrike(Feature):
    def __init__(self):
        super().__init__(
            name="Cunning Strike", origin="Rogue Level 5", usage_tags=["control"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Trade Sneak Attack dice for an extra effect."),
            Facts(
                (
                    ("Trigger", "You deal Sneak Attack damage; add one effect below"),
                    (
                        "Cost",
                        "Remove the effect's dice from the Sneak Attack before rolling",
                    ),
                    (
                        "Timing",
                        "The effect happens immediately after the attack's damage is dealt",
                    ),
                    ("Save DC", dc_formula(Ability.DEXTERITY)),
                )
            ),
            Option(
                "Effects (choose one)",
                (
                    Table(
                        ("Effect", "Cost", "Result"),
                        (
                            (
                                "Poison",
                                "1d6",
                                "Constitution save. Failed: Poisoned for 1 minute; it repeats the save at the end of each of its turns, ending the effect on a success. You need a Poisoner's Kit on your person.",
                            ),
                            (
                                "Trip",
                                "1d6",
                                "A Large or smaller target makes a Dexterity save. Failed: Prone.",
                            ),
                            (
                                "Withdraw",
                                "1d6",
                                "Immediately after the attack, move up to half your Speed without provoking Opportunity Attacks.",
                            ),
                        ),
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You've developed cunning ways to use your Sneak Attack. When you deal Sneak Attack damage, you can add one of the following Cunning Strike effects. Each effect has a die cost, which is the number of Sneak Attack dice you must forgo to add the effect. You remove the die before rolling, and the effect occurs immediately after the attack's damage is dealt. For example, if you add the Poison effect, remove 1d6 from the Sneak Attack's damage before rolling.\n"
            "If a Cunning Strike requires a saving throw, the DC equals 8 plus your Dexterity modifier and Proficiency Bonus.\n"
            "    * Poison (Cost: 1d6). You add a toxin to your strike, forcing the target to make a Constitution saving throw. On a failed save, the target has the Poisoned condition for 1 minute. At the end of each of its turns, the poisoned target repeats the save, ending the effect on a success.\n"
            "   To use this effect, you must have a Poisoner's Kit on your person.\n"
            "    * Trip (Cost: 1d6). If the target is Large or smaller, it must succeed on a Dexterity saving throw or have the Prone condition.\n"
            "    * Withdraw (Cost: 1d6). Immediately after the attack, you move up to half your speed without provoking Opportunity Attacks."
        )
        return description

    def calculate_dc(self, character: CharacterView) -> int:
        return save_dc(
            character.get_dexterity_modifier(), character.get_proficiency_bonus()
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class UncannyDodge(Feature):
    def __init__(self):
        super().__init__(
            name="Uncanny Dodge",
            origin="Rogue Level 5",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "An attacker you can see hits you with an attack roll"),
                    ("Effect", "Halve the attack's damage against you (round down)"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When an attacker that you can see hits you with an attack roll, you can take a Reaction to halve the attack's damage against you (round down)."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Asked as an attack roll by an attacker it can see hits its owner,
        # before the damage, which it halves (rounded down, before
        # Resistance); its Reaction (its activation) is spent.
        return [
            CombatEffect(
                name="Uncanny Dodge",
                spends_use=False,
                trigger=CombatTrigger(TriggerEvent.HIT_BY, sees=True),
                damage_reduction=HALF_DAMAGE,
            )
        ]


class Evasion(Feature):
    def __init__(self):
        super().__init__(name="Evasion", origin="Rogue Level 7", usage_tags=["buff"])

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
                        "Can't be used while you have the Incapacitated condition",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can nimbly dodge out of the way of certain dangers. When you're subjected to an effect that allows you to make a Dexterity saving throw to take only half damage, you instead take no damage if you succeed on the saving throw and only half damage if you fail. You can't use this feature if you have the Incapacitated condition."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_modifiers(self, character: CharacterView | None) -> tuple[Modifier, ...]:
        # Always on: counted in the saves the simulator rolls (plan step 9.5).
        return (EvasionModifier(),)

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Nothing to pick: it changes its owner's saves (combat_modifiers).
        return []


class ReliableTalent(Feature):
    def __init__(self):
        super().__init__(name="Reliable Talent", origin="Rogue Level 7")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Applies to",
                        "Ability checks that use one of your skill or tool proficiencies",
                    ),
                    ("Effect", "Treat a d20 roll of 9 or lower as a 10"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Whenever you make an ability check that uses one of your skill or tool proficiencies, you can treat a d20 roll of 9 or lower as a 10."
        return description


class ImprovedCunningStrike(Feature):
    def __init__(self):
        super().__init__(name="Improved Cunning Strike", origin="Rogue Level 11")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Cunning Strike",
                        "Use up to two effects when you deal Sneak Attack damage, paying the die cost for each",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can use up to two Cunning Strike effects when you deal Sneak Attack damage, paying the die cost for each effect."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class DeviousStrikes(Feature):
    def __init__(self):
        super().__init__(
            name="Devious Strikes", origin="Rogue Level 14", usage_tags=["control"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("New Cunning Strike effects, using your Cunning Strike save DC."),
            Option(
                "New effects",
                (
                    Table(
                        ("Effect", "Cost", "Result"),
                        (
                            (
                                "Daze",
                                "2d6",
                                "Constitution save. Failed: on its next turn it can do only one of: move, take an action, or take a Bonus Action.",
                            ),
                            (
                                "Obscure",
                                "3d6",
                                "Dexterity save. Failed: Blinded until the end of its next turn.",
                            ),
                            (
                                "Knock Out",
                                "6d6",
                                "Constitution save. Failed: Unconscious for 1 minute or until it takes any damage; it repeats the save at the end of its turns, ending the effect on a success.",
                            ),
                        ),
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You've practiced new ways to use your Sneak Attack deviously. The following effects are now among your Cunning Strike options.\n"
            "Daze (Cost: 2d6). The target must succeed on a Constitution saving throw, or on its next turn, it can do only one of the following: move or take an action or a Bonus Action.\n"
            "Knock Out (Cost: 6d6). The target must succeed on a Constitution saving throw, or it has the Unconscious condition for 1 minute or until it takes any damage. The Unconscious target repeats the save at the end of its turns, ending the effect on itself on a success.\n"
            "Obscure (Cost: 3d6). The target must succeed on a Dexterity saving throw, or it has the Blinded condition until the end of its next turn."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class SlipperyMind(Feature):
    def __init__(self):
        super().__init__(
            name="Slippery Mind",
            origin="Rogue Level 15",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._choice = SavingThrowProficiencyChoice(
            [Ability.WISDOM, Ability.CHARISMA],
            list(Ability),
            count=2,
            error_prefix="Slippery Mind",
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your mind is exceptionally difficult to control."),
            Facts((("Saving throw proficiency", "Wisdom and Charisma"),)),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "Your mind is exceptionally difficult to control. You gain proficiency in Wisdom and Charisma saving throws."


class Elusive(Feature):
    def __init__(self):
        super().__init__(name="Elusive", origin="Rogue Level 18", usage_tags=["buff"])

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "You're so evasive that attackers rarely gain the upper hand against you."
            ),
            Facts(
                (
                    ("Effect", "No attack roll can have Advantage against you"),
                    ("Exception", "Not while you have the Incapacitated condition"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You're so evasive that attackers rarely gain the upper hand against you. No attack roll can have advantage against you unless you have the Incapacitated condition."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class StrokeOfLuck(Feature):
    def __init__(self):
        super().__init__(
            name="Stroke of Luck",
            origin="Rogue Level 20",
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.SHORT_OR_LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-rest box is in the panel below.
        return [
            Facts(
                (
                    ("Trigger", "You fail a d20 Test"),
                    ("Effect", "Turn the roll into a 20"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You have a marvelous knack for succeeding when you need to. If you fail a d20 Test, you can turn the roll into a 20.\n"
            "Once you use this feature, you can't use it again until you finish a Short or Long Rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF
