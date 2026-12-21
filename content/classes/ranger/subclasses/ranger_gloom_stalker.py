from rules.abilities import Ability
from rules.creatures import Sense
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureTrigger,
)
from engine.features.improvements import (
    GrantOrExtendSense,
    InitiativeBonus,
    SavingThrowProficiencyOrAlternative,
)
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import MAX_ABILITY_MODIFIER
from combat_effects.combat_effect import CombatEffect
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.ranger.ranger import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass, CharacterClass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class DreadAmbusher(Feature):
    def __init__(self):
        super().__init__(
            name="Dread Ambusher",
            origin="Gloom Stalker Ranger Level 3",
            usage_tags=["buff", "damage"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Wisdom modifier.",
            ),
        )

    def apply(self, ledger_writer: LedgerWriter):
        InitiativeBonus(lambda cs: cs.get_wisdom_modifier()).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Dreadful Strike's uses are in the panel below.
        return [
            Paragraph("You set fearsome ambushes."),
            Facts(
                (
                    (
                        "Ambusher's Leap",
                        "At the start of your first turn of each combat, your Speed increases by 10 feet until the end of that turn",
                    ),
                    (
                        "Dreadful Strike",
                        "Once per turn, when you hit a creature with a weapon, deal an extra 2d6 Psychic damage. Wisdom modifier (minimum once) times per Long Rest.",
                    ),
                    (
                        "Initiative Bonus",
                        "Add your Wisdom modifier to Initiative rolls",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You have mastered the art of creating fearsome ambushes, granting you the following benefits.\n"
            "Ambusher's Leap. At the start of your first turn of each combat, your speed increases by 10 feet until the end of that turn.\n"
            "Dreadful Strike. When you attack a creature and hit it with a weapon, you can deal an extra 2d6 Psychic damage. You can use this benefit only once per turn, you can use it a number of times equal to your Wisdom modifier (minimum of once), and you regain all expended uses when you finish a Long Rest.\n"
            "Initiative Bonus. When you roll Initiative, you can add your Wisdom modifier to the roll."
        )
        return description

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_wisdom_modifier())


class GloomStalkerSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Gloom Stalker Spells", origin="Gloom Stalker Ranger Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Ranger level shown, you always have these spells prepared."
            ),
            Table(
                ("Ranger level", "Spell"),
                (
                    ("3", "Disguise Self"),
                    ("5", "Rope Trick"),
                    ("9", "Fear"),
                    ("13", "Greater Invisibility"),
                    ("17", "Seeming"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you reach a Ranger level specified in the Gloom Stalker spells table, you thereafter always have the listed spells prepared."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its spells are in the picker as spells.
        return []


class UmbralSight(Feature):
    def __init__(self):
        super().__init__(
            name="Umbral Sight",
            origin="Gloom Stalker Ranger Level 3",
            activation=FeatureActivation(range="60 Feet"),
            usage_tags=["buff"],
        )
        self._darkvision = GrantOrExtendSense(Sense.DARKVISION, 60)

    def apply(self, ledger_writer: LedgerWriter):
        self._darkvision.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Darkvision",
                        "60 feet, or +60 feet if you already have Darkvision",
                    ),
                    (
                        "Unseen",
                        "While entirely in Darkness, you're Invisible to any creature that relies on Darkvision to see you there",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain Darkvision with a range of 60 feet. If you already have Darkvision when you gain this feature, its range increases by 60 feet.\n"
            "You are also adept at evading creatures that rely on Darkvision. While entirely in Darkness, you have the Invisible condition to any creature that relies on Darkvision to see you in that Darkness."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class IronMind(Feature):
    def __init__(self):
        super().__init__(
            name="Iron Mind",
            origin="Gloom Stalker Ranger Level 7",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )

    def apply(self, ledger_writer: LedgerWriter):
        # Wisdom, or - if already proficient - Intelligence or Charisma (the
        # first one lacked; the rule offers no other alternative).
        SavingThrowProficiencyOrAlternative(
            Ability.WISDOM, [Ability.INTELLIGENCE, Ability.CHARISMA]
        ).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("You have honed your ability to resist mind-altering powers."),
            Facts(
                (
                    ("Saving throw proficiency", "Wisdom"),
                    (
                        "Already proficient",
                        "Instead gain proficiency in Intelligence or Charisma saving throws (your choice)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You have honed your ability to resist mind-altering powers. You gain proficiency in Wisdom saving throws. If you already have this proficiency, you instead gain proficiency in Intelligence or Charisma saving throws (your choice)."
        return description


class StalkersFlurry(Feature):
    def __init__(self):
        super().__init__(
            name="Stalker's Flurry",
            origin="Gloom Stalker Ranger Level 11",
            activation=FeatureActivation(
                duration="Until Start of Your Next Turn", range="10 Feet"
            ),
            usage_tags=["damage", "control"],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.WISDOM)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Dreadful Strike's Psychic damage becomes 2d8, and when you use it you can add one effect:"
            ),
            Option(
                "Sudden Strike",
                (
                    Facts(
                        (
                            (
                                "Attack",
                                "Another attack with the same weapon against a different creature within 5 feet of the original target and within the weapon's range",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Mass Fear",
                (
                    Facts(
                        (
                            (
                                "Area",
                                "The target and each creature within 10 feet of it",
                            ),
                            (
                                "Save",
                                f"Wisdom save against your spell save DC ({dc_formula(Ability.WISDOM)})",
                            ),
                            ("Failed", "Frightened until the start of your next turn"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The Psychic damage of your Dreadful Strike becomes 2d8. In addition, when you use the Dreadful Strike effect of your Dread Ambusher feature, you can use one of the following additional effects.\n"
            "Sudden Strike. You can make another attack with the same weapon against a different creature that is within 5 feet of the original target and that is within the weapon's range.\n"
            "Mass Fear. The target and each creature within 10 feet of it must make a wisdom saving throw against your spell save DC. On a failed save, a creature has the Frightened condition until the start of your next turn."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class ShadowyDodge(Feature):
    def __init__(self):
        super().__init__(
            name="Shadowy Dodge",
            origin="Gloom Stalker Ranger Level 15",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "A creature makes an attack roll against you"),
                    ("Effect", "Impose Disadvantage on the roll"),
                    (
                        "Teleport",
                        "Hit or miss, teleport up to 30 feet to an unoccupied space you can see",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When a creature makes an attack roll against you, you can take a Reaction to impose Disadvantage on that roll. Whether the attack hits or misses, you can teleport up to 30 feet to an unoccupied space that you can see."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class RangerGloomStalkerLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DreadAmbusher())
        data.add_feature(UmbralSight())
        data.add_feature(GloomStalkerSpells())
        data.add_spell(Spells.DisguiseSelf)


@attr.dataclass
class RangerGloomStalkerLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.RopeTrick)


@attr.dataclass
class RangerGloomStalkerLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(IronMind())


@attr.dataclass
class RangerGloomStalkerLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Fear)


@attr.dataclass
class RangerGloomStalkerLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            StalkersFlurry(),
            extends=DreadAmbusher,
        )


@attr.dataclass
class RangerGloomStalkerLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterInvisibility)


@attr.dataclass
class RangerGloomStalkerLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ShadowyDodge())


@attr.dataclass
class RangerGloomStalkerLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Seeming)


class RangerGloomStalkerCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.GLOOM_STALKER.value,
            skills=skills,
        )


class RangerGloomStalkerMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.GLOOM_STALKER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RangerSubclass.GLOOM_STALKER,
    character_class=CharacterClass.RANGER,
    args_class=RangerGloomStalkerCustomStarterClassArgs,
    levels={
        3: RangerGloomStalkerLevel3,
        5: RangerGloomStalkerLevel5,
        7: RangerGloomStalkerLevel7,
        9: RangerGloomStalkerLevel9,
        11: RangerGloomStalkerLevel11,
        13: RangerGloomStalkerLevel13,
        15: RangerGloomStalkerLevel15,
        17: RangerGloomStalkerLevel17,
    },
)
