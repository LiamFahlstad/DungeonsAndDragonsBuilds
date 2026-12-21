from engine.features.feature import Feature, FeatureActivation, FeatureTarget
from engine.features.improvements import GrantArmorTraining, GrantWeaponProficiency
from content.items.weapons import WeaponProficiency
from rules.armor import ArmorType
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.bard.bard import BardMulticlassBuilder, BardCustomStarterClassArgs
from engine.character.grants import Grants
from rules.classes import BardSubclass2014, CharacterClass
from rules.abilities import Skill
from content.feats import fighting_styles
from engine.spells.spell_list import SpellPick


class BonusProficiencies(Feature):
    def __init__(self):
        super().__init__(
            name="Bonus Proficiencies", origin="College of Swords Bard Level 3"
        )

    def apply(self, ledger_writer: LedgerWriter):
        # "...proficiency with medium armor and the scimitar."
        GrantWeaponProficiency([WeaponProficiency.SCIMITAR]).apply(ledger_writer)
        GrantArmorTraining([ArmorType.MEDIUM]).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Armor proficiency", "Medium armor"),
                    ("Weapon proficiency", "Scimitar"),
                    (
                        "Spellcasting focus",
                        "Any Simple or Martial melee weapon you're proficient with, for your Bard spells",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you join the College of Swords at 3rd level, you gain proficiency with medium armor and the scimitar.\n"
            "\n"
            "If you're proficient with a simple or martial melee weapon, you can use it as a spellcasting focus for your bard spells."
        )
        return description


class BladeFlourish(Feature):
    def __init__(self):
        super().__init__(
            name="Blade Flourish",
            origin="College of Swords Bard Level 3",
            activation=FeatureActivation(duration="Until Start of Next Turn"),
            usage_tags=["damage", "buff"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Show off martial prowess with each Attack action."),
            Facts(
                (
                    (
                        "Speed",
                        "When you take the Attack action on your turn, your walking speed increases by 10 feet until the end of the turn",
                    ),
                    (
                        "Trigger",
                        "A weapon attack from that action hits a creature: you can use one flourish below (one per turn)",
                    ),
                    ("Cost", "One use of Bardic Inspiration; roll the die"),
                )
            ),
            Option(
                "Flourishes",
                (
                    Facts(
                        (
                            (
                                "Defensive",
                                "The target takes extra damage equal to the roll, and you add the roll to your AC until the start of your next turn",
                            ),
                            (
                                "Slashing",
                                "The target and any other creature of your choice you can see within 5 feet of you take extra damage equal to the roll",
                            ),
                            (
                                "Mobile",
                                "The target takes extra damage equal to the roll and is pushed up to 5 feet + the roll away from you. You can then immediately use your reaction to move up to your walking speed to an unoccupied space within 5 feet of it.",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "At 3rd level, you learn to conduct impressive displays of martial prowess and speed.\n"
            "\n"
            "Whenever you take the Attack action on your turn, your walking speed increases by 10 feet until the end of the turn, and if a weapon attack that you make as part of this action hits a creature, you can use one of the following Blade Flourish options of your choice. You can use only one Blade Flourish option per turn.\n"
            "\n"
            "Defensive Flourish. You can expend one use of your Bardic Inspiration to cause the weapon to deal extra damage to the target you hit. The damage equals the number you roll on the Bardic Inspiration die. You also add the number rolled to your AC until the start of your next turn.\n"
            "\n"
            "Slashing Flourish. You can expend one use of your Bardic Inspiration to cause the weapon to deal extra damage to the target you hit and to any other creature of your choice that you can see within 5 feet of you. The damage equals the number you roll on the Bardic Inspiration die.\n"
            "\n"
            "Mobile Flourish. You can expend one use of your Bardic Inspiration to cause the weapon to deal extra damage to the target you hit. The damage equals the number you roll on the Bardic Inspiration die. You can also push the target up to 5 feet away from you, plus a number of feet equal to the number you roll on that die. You can then immediately use your reaction to move up to your walking speed to an unoccupied space within 5 feet of the target."
        )
        return description


class ExtraAttack(Feature):
    def __init__(self):
        super().__init__(
            name="Extra Attack",
            origin="College of Swords Bard Level 6",
            usage_tags=["damage"],
        )

    def attacks_per_attack_action(self, character: CharacterView | None) -> int:
        # "You can attack twice instead of once whenever you take the Attack
        # action on your turn."
        return 2

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Attack action", "Attack twice instead of once"),))]

    def get_description(self, character: CharacterView) -> str:
        description = "Starting at 6th level, you can attack twice, instead of once, whenever you take the Attack action on your turn."
        return description


class MastersFlourish(Feature):
    def __init__(self):
        super().__init__(
            name="Master's Flourish",
            origin="College of Swords Bard Level 14",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You use a Blade Flourish option"),
                    (
                        "Effect",
                        "Roll a d6 and use it instead of expending a Bardic Inspiration die",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Starting at 14th level, whenever you use a Blade Flourish option, you can roll a d6 and use it instead of expending a Bardic Inspiration die."
        return description


@attr.dataclass
class BardSwordsLevel3(class_builder.SubclassLevel3):
    fighting_style: fighting_styles.FightingStyle

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BonusProficiencies())
        data.add_feature(BladeFlourish())
        data.add_fighting_style(self.fighting_style)


@attr.dataclass
class BardSwordsLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ExtraAttack())


@attr.dataclass
class BardSwordsLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            MastersFlourish(),
            extends=BladeFlourish,
        )


class BardSwordsCustomStarterClassArgs(BardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BardSubclass2014.SWORD.value,
            skills=skills,
        )


class BardSwordsMulticlassBuilder(BardMulticlassBuilder):

    def __init__(
        self,
        bard_level_features: class_builder.BaseClassLevelFeatures,
        bard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            bard_level_features=bard_level_features,
            bard_level=bard_level,
            subclass=BardSubclass2014.SWORD.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=BardSubclass2014.SWORD,
    character_class=CharacterClass.BARD,
    args_class=BardSwordsCustomStarterClassArgs,
    levels={
        3: BardSwordsLevel3,
        6: BardSwordsLevel6,
        14: BardSwordsLevel14,
    },
)
