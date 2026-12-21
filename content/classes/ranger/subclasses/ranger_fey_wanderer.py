from rules.abilities import Ability, Skill
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.features.improvements import SkillBonus, SkillProficiencyChoice
from engine.character.view import CharacterView
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import MAX_ABILITY_MODIFIER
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


class DreadfulStrikes(Feature):
    def __init__(self):
        super().__init__(
            name="Dreadful Strikes",
            origin="Fey Wanderer Ranger Level 3",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Mind-scarring magic from the murky hollows of the Feywild."),
            Facts(
                (
                    ("Trigger", "You hit a creature with a weapon"),
                    ("Damage", "Extra 1d4 Psychic damage (1d6 from Ranger level 11)"),
                    ("Limit", "A target takes this extra damage only once per turn"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can augment your weapon strikes with mind-scarring magic drawn from the murky hollows of the Feywild. When you hit a creature with a weapon, you can deal an extra 1d4 Psychic damage to the target, which can take this extra damage only once per turn. The extra damage increases to 1d6 when you reach Ranger level 11."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class FeyWandererSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Fey Wanderer Spells", origin="Fey Wanderer Ranger Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Ranger level shown, you always have these spells prepared."
            ),
            Table(
                ("Ranger level", "Spell"),
                (
                    ("3", "Charm Person"),
                    ("5", "Misty Step"),
                    ("9", "Summon Fey"),
                    ("13", "Dimension Door"),
                    ("17", "Mislead"),
                ),
            ),
            Paragraph(
                "You also have a fey blessing: choose a Feywild Gift or roll for it."
            ),
            Table(
                ("1d6", "Feywild Gift"),
                (
                    (
                        "1",
                        "Illusory butterflies flutter around you while you take a Short or Long Rest.",
                    ),
                    ("2", "Flowers bloom from your hair each dawn."),
                    (
                        "3",
                        "You faintly smell of cinnamon, lavender, nutmeg, or another comforting herb or spice.",
                    ),
                    ("4", "Your shadow dances while no one is looking directly at it."),
                    ("5", "Horns or antlers sprout from your head."),
                    ("6", "Your skin and hair change color each dawn."),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach a Ranger level specified in the Fey Wanderer spells table, you thereafter always have the listed spells prepared.\n"
            "Fey Wanderer Spells\n"
            "Ranger Level	Spell\n"
            "3	Charm Person\n"
            "5	Misty Step\n"
            "9	Summon Fey\n"
            "13	Dimension Door\n"
            "17	Mislead\n"
            "You also possess a fey blessing. Choose it from the Feywild Gifts table or determine it randomly:\n"
            "1d6	Gift\n"
            "1	Illusory butterflies flutter around you while you take a Short or Long Rest.\n"
            "2	Flowers bloom from your hair each dawn.\n"
            "3	You faintly smell of cinnamon, lavender, nutmeg, or another comforting herb or spice.\n"
            "4	Your shadow dances while no one is looking directly at it.\n"
            "5	Horns or antlers sprout from your head.\n"
            "6	Your skin and hair change color each dawn."
        )
        return description


class OtherworldlyGlamour(Feature):
    VALID_SKILLS = [Skill.DECEPTION, Skill.PERFORMANCE, Skill.PERSUASION]

    def __init__(self, skill: Skill):
        self.skill = skill
        super().__init__(
            name="Otherworldly Glamour", origin="Fey Wanderer Ranger Level 3"
        )
        self._skill = SkillProficiencyChoice(
            [skill], self.VALID_SKILLS, count=1, error_prefix="Otherworldly Glamour"
        )

    def apply(self, ledger_writer: LedgerWriter):
        # "Whenever you make a Charisma check, you gain a bonus to the check
        # equal to your Wisdom modifier (Minimum of +1)." A formula per skill,
        # so both the Wisdom modifier and the skill's ability are final.
        for skill in Skill:
            SkillBonus(skill, self._charisma_check_bonus(skill)).apply(ledger_writer)
        self._skill.apply(ledger_writer)

    @staticmethod
    def _charisma_check_bonus(skill: Skill):
        def bonus(cs: CharacterView) -> int:
            if cs.get_skill_ability(skill) != Ability.CHARISMA:
                return 0
            return max(1, cs.get_wisdom_modifier())

        return bonus

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Charisma checks", "+ Wisdom modifier (minimum +1)"),
                    ("Skill", f"Proficiency in {self.skill.value}"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Whenever you make a Charisma check, you gain a bonus to the check equal to your Wisdom modifier (Minimum of +1).\n"
            "You also gain proficiency in one of these skills of your choice: Deception, Performance, or Persuasion. "
            f"You chose {self.skill.value}."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class BeguilingTwist(Feature):
    def __init__(self):
        super().__init__(
            name="Beguiling Twist",
            origin="Fey Wanderer Ranger Level 7",
            activation=FeatureActivation(
                action_type=ActionType.REACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="120 Feet",
            ),
            usage_tags=["buff", "control"],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.WISDOM)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Feywild magic guards your mind."),
            Facts(
                (
                    (
                        "Defense",
                        "Advantage on saves to avoid or end the Charmed or Frightened condition",
                    ),
                )
            ),
            Option(
                "Twist the charm",
                (
                    Facts(
                        (
                            ("Action", "Reaction"),
                            (
                                "Trigger",
                                "You or a creature you can see within 120 feet succeeds on a save to avoid or end Charmed or Frightened",
                            ),
                            (
                                "Target",
                                "A different creature you can see within 120 feet",
                            ),
                            (
                                "Save",
                                f"Wisdom save against your spell save DC ({dc_formula(Ability.WISDOM)})",
                            ),
                            (
                                "Failed",
                                "Charmed or Frightened (your choice) for 1 minute; it repeats the save at the end of each of its turns, ending the effect on a success",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The magic of the Feywild guards your mind. You have advantage on saving throws to avoid or end the Charmed or Frightened condition.\n"
            "In addition, whenever you or a creature you can see within 120 feet of you succeeds on a saving throw to avoid or end the Charmed or Frightened condition, you can take a Reaction to force a different creature you can see within 120 feet of yourself to make a Wisdom save against your spell save DC. On a failed save, the target is charmed or frightened (your choice) for 1 minute. The target repeats the save at the end of each of its turns, ending the effect on itself on a success."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class FeyReinforcements(Feature):
    def __init__(self):
        super().__init__(
            name="Fey Reinforcements", origin="Fey Wanderer Ranger Level 11"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Spell", "Summon Fey, without a Material component"),
                    (
                        "Free casting",
                        "Cast it once without a spell slot; regain this when you finish a Long Rest",
                    ),
                    (
                        "No Concentration",
                        "When you start casting it, you can drop its Concentration; its duration becomes 1 minute for that casting",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can cast Summon Fey without a Material component. You can also cast it once without a spell slot, and you regain the ability to cast it in this way when you finish a Long Rest.\n"
            "Whenever you start casting the spell, you can modify it so that it doesn't require Concentration. If you do so, the spell's duration becomes 1 minute for the casting."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class MistyWanderer(Feature):
    def __init__(self):
        super().__init__(
            name="Misty Wanderer",
            origin="Fey Wanderer Ranger Level 15",
            activation=FeatureActivation(range="5 Feet"),
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Wisdom modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Wisdom modifier, minimum of once) are in the panel below.
        return [
            Facts(
                (
                    ("Free casting", "Cast Misty Step without expending a spell slot"),
                    (
                        "Passenger",
                        "When you cast Misty Step, bring one willing creature you can see within 5 feet; it teleports to an unoccupied space of your choice within 5 feet of your destination",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can cast Misty Step without expending a spell slot. You can do so a number of times equal to your Wisdom modifier (minimum of once), and you regain all expended uses when you finish a Long Rest.\n"
            "In addition, whenever you cast Misty Step, you can bring along one willing creature you can see within 5 feet of yourself. That creature teleports to an unoccupied space of your choice within 5 feet of your destination space."
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_wisdom_modifier())


@attr.dataclass
class RangerFeyWandererLevel3(class_builder.SubclassLevel3):
    # Otherworldly Glamour: Deception, Performance, or Persuasion.
    skill: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DreadfulStrikes())
        data.add_feature(FeyWandererSpells())
        data.add_feature(OtherworldlyGlamour(self.skill))
        data.add_spell(Spells.CharmPerson)


@attr.dataclass
class RangerFeyWandererLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MistyStep)


@attr.dataclass
class RangerFeyWandererLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BeguilingTwist())


@attr.dataclass
class RangerFeyWandererLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.SummonFey)


@attr.dataclass
class RangerFeyWandererLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FeyReinforcements())


@attr.dataclass
class RangerFeyWandererLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DimensionDoor)


@attr.dataclass
class RangerFeyWandererLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MistyWanderer())


@attr.dataclass
class RangerFeyWandererLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Mislead)


class RangerFeyWandererCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.FEY_WANDERER.value,
            skills=skills,
        )


class RangerFeyWandererMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.FEY_WANDERER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RangerSubclass.FEY_WANDERER,
    character_class=CharacterClass.RANGER,
    args_class=RangerFeyWandererCustomStarterClassArgs,
    levels={
        3: RangerFeyWandererLevel3,
        5: RangerFeyWandererLevel5,
        7: RangerFeyWandererLevel7,
        9: RangerFeyWandererLevel9,
        11: RangerFeyWandererLevel11,
        13: RangerFeyWandererLevel13,
        15: RangerFeyWandererLevel15,
        17: RangerFeyWandererLevel17,
    },
)
