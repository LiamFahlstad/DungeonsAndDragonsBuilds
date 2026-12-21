from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
)
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.character.known_spells import FeatureSpell
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph
from content.spells import spell_classes as Spells
from typing import Annotated, Optional
import attr
from content.classes import class_builder
from content.classes.wizard.wizard import (
    WizardMulticlassBuilder,
    WizardCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WizardSubclass, CharacterClass
from rules.abilities import Skill
from engine.character.character_sources import SpellSource
from content.spells import lists
from engine.spells.spell_list import SpellPick


class TransmutationSavant(Feature):
    def __init__(self):
        super().__init__(
            name="Transmutation Savant", origin="Transmuter Wizard Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Add Transmutation spells to your spellbook for free."),
            Facts(
                (
                    (
                        "Now",
                        "Two Wizard Transmutation spells, each no higher than level 2",
                    ),
                    (
                        "New spell slot levels",
                        "Whenever you gain access to a new level of spell slots in this class, one Wizard Transmutation spell of a level you have slots for",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Choose two Wizard spells from the Transmutation school, each of which must be no higher than level 2, and add them to your spellbook for free.\n"
            "In addition, whenever you gain access to a new level of spell slots in this class, you can add one Wizard spell from the Transmutation school to your spellbook for free. The chosen spell must be of a level for which you have spell slots."
        )
        return description


class TransmutersStone(Feature):
    def __init__(self):
        super().__init__(
            name="Transmuter's Stone",
            origin="Transmuter Wizard Level 3",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Create a magic stone after each Long Rest; it lasts until you make another. You can use it as a Spellcasting Focus for your Wizard spells."
            ),
            Facts(
                (
                    (
                        "Bearer",
                        "Gains proficiency in Constitution saving throws, plus the benefit you chose",
                    ),
                    (
                        "Change benefit",
                        "When you cast a Transmutation spell using a spell slot",
                    ),
                )
            ),
            Option(
                "Benefits (choose one)",
                (
                    Facts(
                        (
                            (
                                "Darkvision",
                                "Darkvision 60 feet, or +60 feet to existing Darkvision",
                            ),
                            (
                                "Resistance",
                                "Resistance to Acid, Cold, Fire, Lightning, Poison or Thunder damage (your choice)",
                            ),
                            ("Speed", "Speed +10 feet"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you finish a Long Rest, you can create a magic stone that lasts until you use this feature again. The stone is a Tiny object, and you can use it as a Spellcasting Focus for your Wizard spells. A creature with the stone in its possession gains proficiency in Constitution saving throws and one of the following benefits, which you choose when you create the stone. You can change the stone's benefit when you cast a Transmutation spell using a spell slot.\n"
            "    * Darkvision: The bearer gains Darkvision with a range of 60 feet or increases the range of its Darkvision by 60 feet.\n"
            "    * Resistance: The bearer gains Resistance to Acid, Cold, Fire, Lightning, Poison, or Thunder damage (your choice each time you choose this benefit).\n"
            "    * Speed: The bearer's Speed increases by 10 feet."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class WondrousAlteration(Feature):
    def __init__(self):
        super().__init__(
            name="Wondrous Alteration",
            origin="Transmuter Wizard Level 3",
            usage_tags=["buff", "damage", "utility"],
        )

    def granted_spells(self) -> list[FeatureSpell]:
        return [
            FeatureSpell(
                Spells.AlterSelf,
                ruling="Always prepared; cast once without a spell slot per Long Rest",
            )
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "You always have Alter Self prepared, and you can cast it once without a spell slot per Long Rest."
            ),
            Option(
                "Extra benefits by Alter Self option",
                (
                    Facts(
                        (
                            (
                                "Aquatic Adaptation",
                                "While underwater, take the Dash action as a Bonus Action",
                            ),
                            (
                                "Change Appearance",
                                "Advantage on Charisma (Deception) checks",
                            ),
                            (
                                "Natural Weapons",
                                "The growth deals 2d6 damage of its type, and you have Advantage on Constitution saves to maintain Concentration",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You always have the Alter Self spell prepared and can cast it once without expending a spell slot. You regain the ability to cast it in this way when you finish a Long Rest.\n"
            "While under the effects of Alter Self, you gain an additional benefit for each of its options.\n"
            "    * Aquatic Adaptation: While underwater, you can take the Dash action as a Bonus Action.\n"
            "    * Change Appearance: You have Advantage on Charisma (Deception) checks.\n"
            "    * Natural Weapons: The damage of your new growth increases to 2d6 damage of the type associated with the growth. You also have Advantage on Constitution saving throws to maintain Concentration."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class EmpoweredTransmutation(Feature):
    def __init__(self):
        super().__init__(
            name="Empowered Transmutation",
            origin="Transmuter Wizard Level 6",
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Intelligence modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Intelligence modifier, minimum of once) are in the panel below.
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You use a spell slot to cast a Transmutation spell that doesn't make an attack roll or force a saving throw, such as Fly or Magic Weapon",
                    ),
                    ("Effect", "Increase the spell's effective level by 1"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you use a spell slot to cast a Transmutation spell that doesn't make an attack roll or force a saving throw, such as Fly or Magic Weapon, you can increase the spell's effective level by 1.\n"
            "You can use this feature a number of times equal to your Intelligence modifier (minimum of once), and you regain all expended uses when you finish a Long Rest."
        )
        return description

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_intelligence_modifier())


class PotentStone(Feature):
    def __init__(self):
        super().__init__(
            name="Potent Stone",
            origin="Transmuter Wizard Level 10",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your Transmuter's Stone is more versatile."),
            Facts(
                (
                    (
                        "Benefits",
                        "Choose up to two when you create the stone. Each option once, except Resistance, which you can take twice with different damage types.",
                    ),
                    (
                        "Change",
                        "Swap either or both when you cast a Transmutation spell using a spell slot",
                    ),
                    (
                        "Mighty Build",
                        "New option: the bearer has Advantage on Strength saves and counts as one size larger for carrying capacity",
                    ),
                    ("Tremorsense", "New option: the bearer gains Tremorsense 30 feet"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Transmuter's Stone is more versatile. When you create your Transmuter's Stone, you can choose up to two benefits. You can choose each option other than Resistance only once. If you choose Resistance twice, you must choose different damage types. You can change either or both benefits when you cast a Transmutation spell using a spell slot.\n"
            "In addition, the following are now among your benefit options for Transmuter's Stone.\n"
            "    * Mighty Build: The bearer has Advantage on Strength saving throws. The bearer also counts as one size larger when determining its carrying capacity.\n"
            "    * Tremorsense: The bearer gains Tremorsense with a range of 30 feet."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class ShapeShifter(Feature):
    def __init__(self):
        super().__init__(name="Shape-Shifter", origin="Transmuter Wizard Level 10")

    def granted_spells(self) -> list[FeatureSpell]:
        return [
            FeatureSpell(
                Spells.Polymorph,
                ruling="Always prepared; cast once without a spell slot per Long Rest",
            )
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Polymorph",
                        "Always prepared; cast it once per Long Rest without a spell slot",
                    ),
                    (
                        "Self-polymorph",
                        "When you target yourself, you can modify it (once per Long Rest) to gain the benefits below",
                    ),
                )
            ),
            Option(
                "Modified Polymorph",
                (
                    Facts(
                        (
                            (
                                "Game Statistics",
                                "You also keep your memories, ability to communicate, Intelligence, Wisdom and Charisma scores, proficiencies, class features and feats",
                            ),
                            (
                                "Transmute Spells",
                                "While shape-shifted, you can cast spells, but only Transmutation spells without costly or consumed Material components",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You always have the Polymorph spell prepared and can cast it once without expending a spell slot. You regain the ability to cast it in this way when you finish a Long Rest.\n"
            "In addition, when you target yourself with the spell, you can modify the spell to gain the benefits below. Once you modify the spell using this feature, you can't do so again until you finish a Long Rest.\n"
            "    * Game Statistics: In addition to retaining the features specified in the spell, you retain your memories and ability to communicate. You also retain your Intelligence, Wisdom, and Charisma scores; proficiencies; class features; and feats.\n"
            "    * Transmute Spells: While shape-shifted, you can cast spells, but only Transmutation spells that don't have a Material component that has a specified cost or that is consumed by the spell."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class MasterTransmuter(Feature):
    def __init__(self):
        super().__init__(
            name="Master Transmuter",
            origin="Transmuter Wizard Level 14",
            activation=FeatureActivation(action_type=ActionType.ACTION),
            usage_tags=["heal", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Spend the magic stored in your Transmuter's Stone for a powerful effect."
            ),
            Facts(
                (
                    ("Action", "Magic action, while you carry the stone"),
                    (
                        "Cost",
                        "The stone crumbles to dust, unless you expend a level 7+ spell slot as part of the action",
                    ),
                )
            ),
            Option(
                "Benefits (choose one)",
                (
                    Facts(
                        (
                            (
                                "Major Transformation",
                                "Spend 10 minutes handling a nonmagical object up to a 10-foot Cube (or eight connected 5-foot Cubes) to turn it into another nonmagical object of similar size and mass and equal or lesser value",
                            ),
                            (
                                "Panacea",
                                "Touch a creature: it regains half its Hit Point maximum (round down), is cured of magical contagions and curses (including Attunement to a cursed item), and stops being Poisoned or Petrified",
                            ),
                            (
                                "Restore Life",
                                "Cast Raise Dead without a spell slot, using the stone for its Material components",
                            ),
                            (
                                "Restore Youth",
                                "Touch a willing creature: its Exhaustion drops to 0 and it permanently appears 3d10 years younger (not below young adulthood)",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "While you carry your Transmuter's Stone, you can take a Magic action to consume the reserve of transmutation magic stored inside and choose one of the following benefits. After you use the stone in this way, it crumbles to dust. You can prevent the stone from crumbling by expending a level 7+ spell slot as part of the Magic action you take using this feature.\n"
            "    * Major Transformation: You can transmute one nonmagical object—no larger than a 10-foot Cube or eight connected 5-foot Cubes—into another nonmagical object of similar size and mass and of equal or lesser value. You must spend 10 minutes handling the object to transform it.\n"
            "    * Panacea: You touch a creature as part of this Magic action, and the target regains a number of Hit Points equal to half its Hit Point maximum (round down). The target is cured of all magical contagions, and any curses affecting the target are lifted, including the target's Attunement to a cursed item. If the target has the Poisoned or Petrified condition, those conditions end.\n"
            "    * Restore Life: You cast the Raise Dead spell without expending a spell slot, using the stone in place of the required Material components.\n"
            "    * Restore Youth: You touch one willing creature as part of this Magic action, and the target's Exhaustion level, if any, decreases to 0, and it permanently appears 3d10 years younger, to a minimum of young adulthood."
        )
        return description


@attr.dataclass
class WizardTransmuterLevel3(class_builder.SubclassLevel3):
    spell_1: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(2)]
    spell_2: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(2)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(TransmutationSavant())
        data.add_feature(TransmutersStone())
        data.add_feature(WondrousAlteration())
        data.add_spell(self.spell_1, source=SpellSource.CHOSEN)
        data.add_spell(self.spell_2, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel5(class_builder.SubclassLevel5):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(3)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(EmpoweredTransmutation())


@attr.dataclass
class WizardTransmuterLevel7(class_builder.SubclassLevel7):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(4)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel9(class_builder.SubclassLevel9):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(5)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PotentStone(),
            extends=TransmutersStone,
        )
        data.add_feature(ShapeShifter())


@attr.dataclass
class WizardTransmuterLevel11(class_builder.SubclassLevel11):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(6)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel13(class_builder.SubclassLevel13):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(7)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            MasterTransmuter(),
            extends=TransmutersStone,
        )


@attr.dataclass
class WizardTransmuterLevel15(class_builder.SubclassLevel15):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(8)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


@attr.dataclass
class WizardTransmuterLevel17(class_builder.SubclassLevel17):
    spell: Annotated[SpellPick, lists.WIZARD_TRANSMUTATION.up_to(9)]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(self.spell, source=SpellSource.CHOSEN)


class WizardTransmuterCustomStarterClassArgs(WizardCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WizardSubclass.TRANSMUTER.value,
            skills=skills,
        )


class WizardTransmuterMulticlassBuilder(WizardMulticlassBuilder):

    def __init__(
        self,
        wizard_level_features: class_builder.BaseClassLevelFeatures,
        wizard_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            wizard_level_features=wizard_level_features,
            wizard_level=wizard_level,
            subclass=WizardSubclass.TRANSMUTER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WizardSubclass.TRANSMUTER,
    character_class=CharacterClass.WIZARD,
    args_class=WizardTransmuterCustomStarterClassArgs,
    levels={
        3: WizardTransmuterLevel3,
        5: WizardTransmuterLevel5,
        6: WizardTransmuterLevel6,
        7: WizardTransmuterLevel7,
        9: WizardTransmuterLevel9,
        10: WizardTransmuterLevel10,
        11: WizardTransmuterLevel11,
        13: WizardTransmuterLevel13,
        14: WizardTransmuterLevel14,
        15: WizardTransmuterLevel15,
        17: WizardTransmuterLevel17,
    },
)
