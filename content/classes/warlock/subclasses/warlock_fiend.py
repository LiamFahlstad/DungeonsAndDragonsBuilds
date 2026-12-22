from rules.abilities import Ability
from rules.classes import CharacterClass
from combat_effects.combat_effect import CombatEffect, CombatHitPoints
from combat_effects.triggers import CombatTrigger, TriggerEvent
from engine.features.feature import (
    Feature,
    FeatureTarget,
    FeatureTrigger,
    FeatureUses,
    RegainedOn,
)
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table, dc_formula
from rules.dice import Dice
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.warlock.warlock import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class FiendSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Fiend Spells",
            origin="Fiend Patron Warlock Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Warlock level shown, you always have these spells prepared."
            ),
            Table(
                ("Warlock level", "Spells"),
                (
                    ("3", "Burning Hands, Command, Scorching Ray, Suggestion"),
                    ("5", "Fireball, Stinking Cloud"),
                    ("7", "Fire Shield, Wall of Fire"),
                    ("9", "Geas, Insect Plague"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The magic of your patron ensures you always have certain spells ready; when you reach a Warlock level specified in the Fiend Spells table, you thereafter always have the listed spells prepared."
        return description


class DarkOnesBlessing(Feature):
    def __init__(self):
        super().__init__(
            name="Dark One's Blessing",
            origin="Fiend Patron Warlock Level 3",
            trigger=FeatureTrigger.ON_HIT,
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You reduce an enemy to 0 Hit Points, or someone else reduces an enemy within 10 feet of you to 0 Hit Points",
                    ),
                    (
                        "Effect",
                        "Charisma modifier + Warlock level Temporary Hit Points (minimum of 1)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you reduce an enemy to 0 Hit Points, you gain Temporary Hit Points equal to your Charisma modifier plus your Warlock level (minimum of 1 Temporary Hit Point). You also gain this benefit if someone else reduces an enemy within 10 feet of you to 0 Hit Points."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        amount = max(
            1,
            character.get_charisma_modifier()
            + character.get_class_level(CharacterClass.WARLOCK),
        )
        return [
            CombatEffect(
                temp_hp=CombatHitPoints(Dice(bonus=amount)),
                targets_self=True,
                spends_use=False,
                # Given at once as the Warlock reduces an enemy to 0, and as
                # someone else does within 10 feet of it (asked when the
                # battle map doesn't know the distance).
                trigger=CombatTrigger(
                    TriggerEvent.REDUCES_TO_ZERO,
                    optional=False,
                    enemy_only=True,
                    others_within_ft=10,
                ),
            )
        ]


class DarkOnesOwnLuck(Feature):
    def __init__(self):
        super().__init__(
            name="Dark One's Own Luck",
            origin="Fiend Patron Warlock Level 6",
            usage_tags=["buff"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Charisma modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Charisma modifier, minimum of once) are in the panel below.
        return [
            Paragraph("Call on your fiendish patron to alter fate in your favor."),
            Facts(
                (
                    ("Trigger", "You make an ability check or a saving throw"),
                    ("Effect", "Add 1d10 to the roll"),
                    (
                        "Timing",
                        "After seeing the roll but before any of its effects occur; once per roll",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can call on your fiendish patron to alter fate in your favor. When you make an ability check or a saving throw, you can use this feature to add 1d10 to your roll. You can do so after seeing the roll but before any of the roll's effects occur.\n"
            "You can use this feature a number of times equal to your Charisma modifier (minimum of once), but you can use it no more than once per roll. You regain all expended uses when you finish a Long Rest."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_charisma_modifier())


class FiendishResilience(Feature):
    def __init__(self):
        super().__init__(
            name="Fiendish Resilience",
            origin="Fiend Patron Warlock Level 10",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Choice",
                        "One damage type other than Force, whenever you finish a Short or Long Rest",
                    ),
                    (
                        "Effect",
                        "Resistance to that type until you choose a different one",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Choose one damage type, other than Force, whenever you finish a Short or Long Rest. You have Resistance to that damage type until you choose a different one with this feature."
        return description


class HurlThroughHell(Feature):
    def __init__(self):
        super().__init__(
            name="Hurl Through Hell",
            origin="Fiend Patron Warlock Level 14",
            usage_tags=["damage", "control"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def number_of_uses(self, character: CharacterView) -> int:
        return 1

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.CHARISMA)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Hurl a creature you hit through the Lower Planes."),
            Facts(
                (
                    (
                        "Trigger",
                        "Once per turn, when you hit a creature with an attack roll",
                    ),
                    (
                        "Save",
                        f"Charisma save against your spell save DC ({dc_formula(Ability.CHARISMA)})",
                    ),
                    (
                        "Failed",
                        "It vanishes through a nightmare landscape: 8d10 Psychic damage unless it's a Fiend, and Incapacitated until the end of your next turn, when it returns to the space it left (or the nearest unoccupied space)",
                    ),
                    (
                        "Limit",
                        "Once per Long Rest; expend a Pact Magic spell slot (no action required) to use it again",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Once per turn when you hit a creature with an attack roll, you can try to instantly transport the target through the Lower Planes. The target must succeed on a Charisma saving throw against your spell save DC, or the target disappears and hurtles through a nightmare landscape. The target takes 8d10 Psychic damage if it isn't a Fiend, and it has the Incapacitated condition until the end of your next turn, when it returns to the space it previously occupied or the nearest unoccupied space.\n"
            "Once you use this feature, you can't use it again until you finish a Long Rest unless you expend a Pact Magic spell slot (no action required) to restore your use of it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


@attr.dataclass
class WarlockFiendLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FiendSpells())
        data.add_feature(DarkOnesBlessing())
        data.add_spell(Spells.BurningHands)
        data.add_spell(Spells.Command)
        data.add_spell(Spells.ScorchingRay)
        data.add_spell(Spells.Suggestion)


@attr.dataclass
class WarlockFiendLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fireball)
        data.add_spell(Spells.StinkingCloud)


@attr.dataclass
class WarlockFiendLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DarkOnesOwnLuck())


@attr.dataclass
class WarlockFiendLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.FireShield)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class WarlockFiendLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Geas)
        data.add_spell(Spells.InsectPlague)


@attr.dataclass
class WarlockFiendLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FiendishResilience())


@attr.dataclass
class WarlockFiendLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(HurlThroughHell())


class WarlockFiendCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_FIEND.value,
            skills=skills,
        )


class WarlockFiendMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_FIEND.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WarlockSubclass.THE_FIEND,
    character_class=CharacterClass.WARLOCK,
    args_class=WarlockFiendCustomStarterClassArgs,
    levels={
        3: WarlockFiendLevel3,
        5: WarlockFiendLevel5,
        6: WarlockFiendLevel6,
        7: WarlockFiendLevel7,
        9: WarlockFiendLevel9,
        10: WarlockFiendLevel10,
        14: WarlockFiendLevel14,
    },
)
