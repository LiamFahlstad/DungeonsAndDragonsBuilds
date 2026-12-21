from rules.classes import CharacterClass
from rules.conditions import Condition
from rules.damage import DamageType
from rules.abilities import Ability
from rules.dice import Die, Dice
from rules.numbers import PSIONIC_ENERGY_DICE_GAINED_AT, psionic_energy_dice, save_dc
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureDice,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
)
from combat_effects.combat_effect import CombatEffect
from engine.features.improvements import DamageResistance
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.known_spells import FeatureSpell
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, dc_formula
from content.spells import spell_classes as Spells
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.fighter.fighter import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import FighterSubclass
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick

PSIONIC_ENERGY_DIE = FeatureDice.from_function(
    "Psionic Energy Die",
    lambda level: Dice(1, psionic_energy_dice(level)[0]),
    from_level=3,
    scales_with=CharacterClass.FIGHTER,
)


class PsionicPower(Feature):
    def __init__(self):
        super().__init__(
            name="Psionic Power",
            origin="Psi Warrior Fighter Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, range="30 Feet"
            ),
            usage_tags=["damage", "buff"],
            uses=FeatureUses(
                max_uses=len(PSIONIC_ENERGY_DICE_GAINED_AT),
                regain_all=RegainedOn.LONG_REST,
                regain_some=(1, RegainedOn.SHORT_REST),
                gained_at=PSIONIC_ENERGY_DICE_GAINED_AT,
            ),
            dice=PSIONIC_ENERGY_DIE,
        )

    def number_of_uses(self, character: CharacterView) -> int:
        return psionic_energy_dice(character.get_class_level(CharacterClass.FIGHTER))[1]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Dice count, size and recharge are in the panel below.
        return [
            Paragraph("Psionic Energy Dice fuel this subclass's powers."),
            Facts(
                (
                    (
                        "Dice",
                        "Only this subclass's features use these dice. You can't use a power that needs a die when all your dice are expended.",
                    ),
                )
            ),
            Option(
                "Protective Field",
                (
                    Facts(
                        (
                            ("Action", "Reaction"),
                            (
                                "Trigger",
                                "You or another creature you can see within 30 feet of you takes damage",
                            ),
                            ("Cost", "Expend one Psionic Energy Die"),
                            (
                                "Reduction",
                                "The die roll + Intelligence modifier (minimum 1)",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Psionic Strike",
                (
                    Facts(
                        (
                            (
                                "Trigger",
                                "Once on each of your turns, right after you hit a target within 30 feet of you with an attack and deal weapon damage to it",
                            ),
                            ("Cost", "Expend one Psionic Energy Die"),
                            (
                                "Damage",
                                "The die roll + Intelligence modifier Force damage",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Telekinetic Movement",
                (
                    Facts(
                        (
                            ("Action", "Magic action"),
                            ("Range", "30 feet"),
                            (
                                "Target",
                                "A loose Large or smaller object, or one willing creature other than you",
                            ),
                            (
                                "Effect",
                                "Move it up to 30 feet to an unoccupied space you can see. A Tiny object can instead go to or from your hand.",
                            ),
                            (
                                "Limit",
                                "Once per Short or Long Rest; expend a Psionic Energy Die (no action required) to use it again",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You harbor a wellspring of psionic energy within yourself. It is represented by your Psionic Energy Dice, which fuel powers you have from this subclass. The Psi Warrior Energy Dice table shows the die size and number of these dice you have when you reach certain Fighter levels.\n"
            "Psi Warrior Energy Dice\n"
            "Fighter Level	Die Size	Number\n"
            "3	D6	4\n"
            "5	D8	6\n"
            "9	D8	8\n"
            "11	D10	8\n"
            "13	D10	10\n"
            "17	D12	12\n"
            "Any features in this subclass that use a Psionic Energy Die use only the dice from this subclass. Some of your powers expend the Psionic Energy Die, as specified in a power’s description, and you can’t use a power if it requires you to use a die when all your Psionic Energy Dice are expended.\n"
            "You regain one of your expended Psionic Energy Dice when you finish a Short Rest, and you regain all of them when you finish a Long Rest.\n"
            "Protective Field. When you or another creature you can see within 30 feet of you takes damage, you can take a Reaction to expend one Psionic Energy Die, roll the die, and reduce the damage taken by the number rolled plus your Intelligence modifier (minimum reduction of 1), as you create a momentary shield of telekinetic force.\n"
            "Psionic Strike. You can propel your weapons with psionic force. Once on each of your turns, immediately after you hit a target within 30 feet of yourself with an attack and deal damage to it with a weapon, you can expend one Psionic Energy Die, rolling it and dealing Force damage to the target equal to the number rolled plus your Intelligence modifier.\n"
            "Telekinetic Movement. You can move an object or a creature with your mind. As a Magic action, choose one target you can see within 30 feet of yourself; the target must be a loose object that is Large or smaller or one willing creature other than you. You transport the target up to 30 feet to an unoccupied space you can see. Alternatively, if the target is a Tiny object, you can transport it to or from your hand.\n"
            "Once you take this action, you can’t do so again until you finish a Short or Long Rest unless you expend a Psionic Energy Die (no action required) to restore your use of it.\n"
            + self._current_values(character)
        )
        return description

    @staticmethod
    def _current_values(character: CharacterView) -> str:
        die, count = psionic_energy_dice(
            character.get_class_level(CharacterClass.FIGHTER)
        )
        intelligence_modifier = character.get_intelligence_modifier()
        return (
            f"Your Psionic Energy Dice right now: {count} {die.notation}s. "
            f"Protective Field reduces damage by {Dice(1, die) + intelligence_modifier} (minimum 1); "
            f"Psionic Strike deals {Dice(1, die) + intelligence_modifier} Force damage."
        )

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST


class TelekineticAdept(Feature):
    def __init__(self):
        super().__init__(
            name="Telekinetic Adept",
            origin="Psi Warrior Fighter Level 7",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration="Until End of Current Turn",
                range="10 Feet",
            ),
            usage_tags=["buff", "control"],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        intelligence_modifier = character.get_intelligence_modifier()
        proficiency_bonus = character.get_proficiency_bonus()
        return save_dc(intelligence_modifier, proficiency_bonus)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Option(
                "Psi-Powered Leap",
                (
                    Facts(
                        (
                            ("Action", "Bonus Action"),
                            (
                                "Effect",
                                "A Fly Speed equal to twice your Speed until the end of the turn",
                            ),
                            (
                                "Limit",
                                "Once per Short or Long Rest; expend a Psionic Energy Die (no action required) to use it again",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Telekinetic Thrust",
                (
                    Facts(
                        (
                            (
                                "Trigger",
                                "You deal damage to a target with Psionic Strike",
                            ),
                            (
                                "Save",
                                f"Strength save ({dc_formula(Ability.INTELLIGENCE)})",
                            ),
                            (
                                "Failed",
                                "Give it the Prone condition, or move it up to 10 feet horizontally",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You have mastered new ways to use your telekinetic abilities, detailed below.\n"
            "Psi-Powered Leap. As a Bonus Action, you gain a Fly Speed equal to twice your Speed until the end of the current turn. Once you take this Bonus Action, you can’t do so again until you finish a Short or Long Rest unless you expend a Psionic Energy Die (no action required) to restore your use of it.\n"
            "Telekinetic Thrust. When you deal damage to a target with your Psionic Strike, you can force the target to make a Strength saving throw (DC 8 plus your Intelligence modifier and Proficiency Bonus). On a failed save, you can give the target the Prone condition or transport it up to 10 feet horizontally."
        )
        return description


class GuardedMind(Feature):
    untriggered = "Its owner's own turn starting isn't an event a row can come with (only a badge's AtTurnStart): pick it as your turn starts."

    def __init__(self):
        super().__init__(
            name="Guarded Mind",
            origin="Psi Warrior Fighter Level 10",
            usage_tags=["buff"],
        )
        self._resistance = DamageResistance(DamageType.PSYCHIC)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Resistance", "Psychic damage"),
                    (
                        "Clear mind",
                        "If you start your turn Charmed or Frightened, expend a Psionic Energy Die (no action required) to end every effect giving you those conditions",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You have Resistance to Psychic damage. Moreover, if you start your turn with the Charmed or Frightened condition, you can expend a Psionic Energy Die (no action required) and end every effect on yourself giving you those conditions."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A Psionic Energy Die of Psionic Power (its parent), no action
        # required (not Psionic Power's action). The Psychic Resistance is
        # the sheet's.
        return [
            CombatEffect(
                ends_conditions=(Condition.CHARMED, Condition.FRIGHTENED),
                targets_self=True,
                action_type=ActionType.NO_ACTION,
                notes=(
                    "If you start your turn with the Charmed or Frightened"
                    " condition.",
                ),
            )
        ]


class BulwarkOfForce(Feature):
    def __init__(self):
        super().__init__(
            name="Bulwark of Force",
            origin="Psi Warrior Fighter Level 15",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until Incapacitated"
                ),
                range="30 Feet",
            ),
            usage_tags=["buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Range", "30 feet"),
                    (
                        "Target",
                        "Up to Intelligence modifier (minimum one) creatures, you included",
                    ),
                    (
                        "Effect",
                        "Half Cover for 1 minute, or until you're Incapacitated",
                    ),
                    (
                        "Recharge",
                        "Once per Long Rest, or expend a Psionic Energy Die (no action required)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can shield yourself and others with telekinetic force. As a Bonus Action, you can choose creatures, including yourself, within 30 feet of yourself, up to a number of creatures equal to your Intelligence modifier (minimum of one creature). Each of the chosen creatures has Half Cover for 1 minute or until you have the Incapacitated condition.\n"
            "Once you use this feature, you can’t do so again until you finish a Long Rest unless you expend a Psionic Energy Die (no action required) to restore your use of it."
        )
        return description


class TelekineticMaster(Feature):
    def __init__(self):
        super().__init__(
            name="Telekinetic Master",
            origin="Psi Warrior Fighter Level 18",
            usage_tags=["damage"],
        )

    def granted_spells(self) -> list[FeatureSpell]:
        return [
            FeatureSpell(
                Spells.Telekinesis,
                Ability.INTELLIGENCE,
                "Always prepared; cast without a spell slot or components",
            )
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Telekinesis",
                        "Always prepared. Cast it without a spell slot or components; Intelligence is its spellcasting ability.",
                    ),
                    (
                        "Attack",
                        "Each turn you concentrate on it (including the turn you cast it), make one weapon attack as a Bonus Action",
                    ),
                    (
                        "Recharge",
                        "Once per Long Rest, or expend a Psionic Energy Die (no action required)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You always have the telekinesis spell prepared. With this feature, you can cast it without a spell slot or components, and your spellcasting ability for it is Intelligence. On each of your turns while you maintain Concentration on it, including the turn when you cast it, you can make one attack with a weapon as a Bonus Action.\n"
            "Once you cast the spell with this feature, you can’t do so in this way again until you finish a Long Rest unless you expend a Psionic Energy Die (no action required) to restore your use of it."
        )
        return description


@attr.dataclass
class FighterPsiWarriorLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PsionicPower())


@attr.dataclass
class FighterPsiWarriorLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            TelekineticAdept(),
            extends=PsionicPower,
        )


@attr.dataclass
class FighterPsiWarriorLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            GuardedMind(),
            extends=PsionicPower,
        )


@attr.dataclass
class FighterPsiWarriorLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BulwarkOfForce())


@attr.dataclass
class FighterPsiWarriorLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(TelekineticMaster())


class FighterPsiWarriorCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.PSI_WARRIOR.value,
            skills=skills,
        )


class FighterPsiWarriorMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.PSI_WARRIOR.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=FighterSubclass.PSI_WARRIOR,
    character_class=CharacterClass.FIGHTER,
    args_class=FighterPsiWarriorCustomStarterClassArgs,
    levels={
        3: FighterPsiWarriorLevel3,
        7: FighterPsiWarriorLevel7,
        10: FighterPsiWarriorLevel10,
        15: FighterPsiWarriorLevel15,
        18: FighterPsiWarriorLevel18,
    },
)
