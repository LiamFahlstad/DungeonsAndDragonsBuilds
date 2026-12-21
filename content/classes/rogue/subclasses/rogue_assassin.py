from rules.dice import DiceRollCondition
from content.classes.rogue.rogue_features import SteadyAim
from engine.features.combat_adjustments import Adjustment, Applies, DropModifier
from combat_effects.combat_effect import CombatEffect
from combat_effects.modifiers import Speed
from engine.features.feature import Feature, FeatureTarget
from engine.features.improvements import InitiativeRollCondition
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, dc_formula
from rules.abilities import Ability
from rules.numbers import save_dc
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.rogue.rogue import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.rogue import rogue_features
from engine.spells.spell_list import SpellPick


class Assassinate(Feature):
    def __init__(self):
        super().__init__(
            name="Assassinate",
            origin="Assassin Rogue Level 3",
            usage_tags=["buff", "damage"],
        )

    def apply(self, ledger_writer: LedgerWriter):
        # "Initiative. You have Advantage on Initiative rolls."
        InitiativeRollCondition(DiceRollCondition.ADVANTAGE).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You're adept at ambushing a target."),
            Facts(
                (
                    ("Initiative", "Advantage on Initiative rolls"),
                    (
                        "Surprising Strikes",
                        "During the first round of each combat, Advantage on attack rolls against any creature that hasn't taken a turn",
                    ),
                    (
                        "Sneak Attack",
                        "If your Sneak Attack hits during that round, the target takes extra damage of the weapon's type equal to your Rogue level",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You're adept at ambushing a target, granting you the following benefits.\n"
            "Initiative. You have Advantage on Initiative rolls.\n"
            "Surprising Strikes. During the first round of each combat, you have Advantage on attack rolls against any creature that hasn't taken a turn. If your Sneak Attack hits any target during that round, the target takes extra damage of the weapon's type equal to your Rogue level."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class AssassinsTools(Feature):
    def __init__(self):
        super().__init__(name="Assassin's Tools", origin="Assassin Rogue Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Tools",
                        "You gain a Disguise Kit and a Poisoner's Kit, and proficiency with both",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain a Disguise Kit and a Poisoner's Kit, and you have proficiency with them."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Tools and their proficiency: nothing to put on a creature in a fight.
        return []


class InfiltrationExpertise(Feature):
    def __init__(self):
        super().__init__(
            name="Infiltration Expertise",
            origin="Assassin Rogue Level 9",
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Masterful Mimicry",
                        "Unerringly mimic another person's speech, handwriting or both, after at least 1 hour studying them",
                    ),
                    ("Roving Aim", "Steady Aim doesn't reduce your Speed to 0"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You are an expert at the following techniques that aid your infiltrations.\n"
            "Masterful Mimicry. You can unerringly mimic another person's speech, handwriting or both if you have spent at least 1 hour studying them.\n"
            "Roving Aim. Your speed isn't reduced to 0 by using Steady Aim."
        )
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Masterful Mimicry isn't for a fight; Roving Aim changes Steady Aim.
        return []

    def combat_adjustments(self, character: CharacterView) -> tuple[Adjustment, ...]:
        # Roving Aim: Steady Aim's badge no longer sets its Speed to 0.
        roving_aim = DropModifier(Speed)
        return (Adjustment(Applies(features=(SteadyAim,)), (roving_aim,)),)


class EnvenomWeapons(Feature):
    def __init__(self):
        super().__init__(
            name="Envenom Weapons",
            origin="Assassin Rogue Level 13",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You use the Poison option of your Cunning Strike"),
                    (
                        "Damage",
                        "Whenever the target fails the save, it also takes 2d6 Poison damage, which ignores Resistance to Poison damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you use the Poison option of your Cunning Strike, the target also takes 2d6 Poison damage whenever it fails the saving throw. This damage ignores Resistance to Poison damage."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class DeathStrike(Feature):
    def __init__(self):
        super().__init__(
            name="Death Strike", origin="Assassin Rogue Level 17", usage_tags=["damage"]
        )

    def calculate_dc(self, character: CharacterView) -> int:
        dexterity_modifier = character.get_dexterity_modifier()
        proficiency_bonus = character.get_proficiency_bonus()
        return save_dc(dexterity_modifier, proficiency_bonus)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You hit with your Sneak Attack on the first round of a combat",
                    ),
                    ("Save", f"Constitution save, DC {dc_formula(Ability.DEXTERITY)}"),
                    ("Failed", "The attack's damage is doubled against the target"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you hit with your Sneak Attack on the first round of a combat, the target must succeed on a Constitution saving throw (DC 8 plus your Dexterity modifier and Proficiency Bonus), or the attack's damage is doubled against the target."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


@attr.dataclass
class RogueAssassinLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(Assassinate())
        data.add_feature(AssassinsTools())


@attr.dataclass
class RogueAssassinLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(InfiltrationExpertise())


@attr.dataclass
class RogueAssassinLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(EnvenomWeapons(), extends=rogue_features.SneakAttack)


@attr.dataclass
class RogueAssassinLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DeathStrike())


class RogueAssassinCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.ASSASSIN.value,
            skills=skills,
        )


class RogueAssassinMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.ASSASSIN.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RogueSubclass.ASSASSIN,
    character_class=CharacterClass.ROGUE,
    args_class=RogueAssassinCustomStarterClassArgs,
    levels={
        3: RogueAssassinLevel3,
        9: RogueAssassinLevel9,
        13: RogueAssassinLevel13,
        17: RogueAssassinLevel17,
    },
)
