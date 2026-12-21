from engine.features.combat_adjustments import PARENT, AddNote, Adjustment
from content.classes.bard.bard_features import BARDIC_INSPIRATION_DIE
from rules.armor import ArmorType
from combat_effects.combat_effect import CombatEffect
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureTrigger,
)
from engine.features.improvements import GrantArmorTraining, GrantWeaponProficiency
from content.items.weapons import WeaponProficiency
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.bard.bard import BardMulticlassBuilder, BardCustomStarterClassArgs
from engine.character.grants import Grants
from rules.classes import BardSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.bard import bard_features
from engine.spells.spell_list import SpellPick


class CombatInspiration(Feature):
    untriggered = "The creature with the Bardic Inspiration die spends it, as it hits or is hit: a trigger on that badge (OnTrigger, Q57), not built yet."

    def __init__(self):
        super().__init__(
            name="Combat Inspiration",
            origin="College of Valor Bard Level 3",
            usage_tags=["buff"],
        )

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It changes how Bardic Inspiration's die can be spent.
        return []

    def combat_adjustments(self, character: CharacterView) -> tuple[Adjustment, ...]:
        # Two more ways to spend its parent's (Bardic Inspiration's) die.
        die = BARDIC_INSPIRATION_DIE.at(character)
        note = (
            f"Combat Inspiration: it can instead add the {die} to its AC against"
            " an attack roll that hits it (a Reaction), or to the damage of an"
            " attack roll it hits with."
        )
        return (Adjustment(PARENT, (AddNote(note),)),)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "A creature with one of your Bardic Inspiration dice can use it for:"
            ),
            Option(
                "Defense",
                (
                    Facts(
                        (
                            ("Action", "Reaction when it's hit by an attack roll"),
                            ("Effect", "Add the roll to its AC against that attack"),
                        )
                    ),
                ),
            ),
            Option(
                "Offense",
                (
                    Facts(
                        (
                            ("Trigger", "Right after it hits with an attack roll"),
                            ("Effect", "Add the roll to the attack's damage"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can use your wit to turn the tide of battle. A creature that has a Bardic Inspiration die from you can use it for one of the following effects.\n"
            "Defense. When the creature is hit by an attack roll, that creature can use its Reaction to roll the Bardic Inspiration die and add the number rolled to its AC against that attack, potentially causing the attack to miss.\n"
            "Offense. Immediately after the creature hits a target with an attack roll, the creature can roll the Bardic Inspiration die and add the number rolled to the attack's damage against the target."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class MartialTraining(Feature):
    def __init__(self):
        super().__init__(
            name="Martial Training",
            origin="College of Valor Bard Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )

    def apply(self, ledger_writer: LedgerWriter):
        # "...proficiency with Martial weapons and training with Medium armor and Shields."
        GrantWeaponProficiency([WeaponProficiency.MARTIAL]).apply(ledger_writer)
        GrantArmorTraining([ArmorType.MEDIUM, ArmorType.SHIELD]).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Weapons", "Proficiency with Martial weapons"),
                    ("Armor", "Training with Medium armor and Shields"),
                    (
                        "Focus",
                        "Use a Simple or Martial weapon as a Spellcasting Focus for spells from your Bard spell list",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain proficiency with Martial weapons and training with Medium armor and Shields.\n"
            "In addition, you can use a Simple or Martial weapon as a Spellcasting Focus to cast spells from your Bard spell list."
        )
        return description


class ExtraAttack(Feature):
    def __init__(self):
        super().__init__(name="Extra Attack", origin="College of Valor Bard Level 6")

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack twice instead of once whenever you take the Attack
        # action on your turn."
        return 2

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Attacks",
                        "Two instead of one whenever you take the Attack action on your turn",
                    ),
                    (
                        "Cantrip",
                        "You can replace one of those attacks with a cantrip that has a casting time of an action",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can attack twice instead of once whenever you take the Attack action on your turn.\n"
            "In addition, you can cast one of your cantrips that has a casting time of an action in place of one of those attacks."
        )
        return description


class BattleMagic(Feature):
    def __init__(self):
        super().__init__(
            name="Battle Magic",
            origin="College of Valor Bard Level 14",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You cast a spell that has a casting time of an action",
                    ),
                    ("Effect", "Bonus Action: make one attack with a weapon"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "After you cast a spell that has a casting time of an action, you can make one attack with a weapon as a Bonus Action."
        return description


@attr.dataclass
class BardValorLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            CombatInspiration(),
            extends=bard_features.BardicInspiration,
        )
        data.add_feature(MartialTraining())


@attr.dataclass
class BardValorLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ExtraAttack())


@attr.dataclass
class BardValorLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BattleMagic())


class BardValorCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass.VALOR.value,
            skills=skills,
        )


class BardValorMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass.VALOR.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=BardSubclass.VALOR,
    character_class=CharacterClass.BARD,
    args_class=BardValorCustomStarterClassArgs,
    levels={
        3: BardValorLevel3,
        6: BardValorLevel6,
        14: BardValorLevel14,
    },
)
