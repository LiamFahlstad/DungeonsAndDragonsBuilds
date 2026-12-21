from engine.features.feature import (
    RegainedOn,
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import (
    SavingThrowProficiencyOrAlternative,
    SkillExpertiseChoice,
    SkillProficiencyChoice,
)
from rules.abilities import Ability, Skill
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.cleric.cleric import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.cleric import cleric_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class BlessingsOfKnowledge(Feature):
    SKILL_POOL = [
        Skill.ARCANA,
        Skill.HISTORY,
        Skill.NATURE,
        Skill.RELIGION,
    ]

    def __init__(self, skill_1: Skill, skill_2: Skill):
        super().__init__(
            name="Blessings of Knowledge",
            origin="Knowledge Domain Cleric Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._skill_1 = skill_1
        self._skill_2 = skill_2
        self._proficiency_choice = SkillProficiencyChoice(
            [skill_1, skill_2],
            self.SKILL_POOL,
            count=2,
            error_prefix="Blessings of Knowledge",
        )
        self._expertise_choice = SkillExpertiseChoice(
            [skill_1, skill_2],
            self.SKILL_POOL,
            count=2,
            error_prefix="Blessings of Knowledge",
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._proficiency_choice.apply(ledger_writer)
        self._expertise_choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Tools",
                        "Proficiency with one type of Artisan's Tools of your choice",
                    ),
                    (
                        "Skills",
                        f"Proficiency and Expertise in {self._skill_1.value} and {self._skill_2.value}",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = f"You gain proficiency with one type of Artisan's Tools of your choice and in {self._skill_1.value} and {self._skill_2.value}. You have Expertise in those two skills."
        return description


class KnowledgeDomainSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Knowledge Domain Spells", origin="Knowledge Domain Cleric Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Cleric level shown, you always have these spells prepared."
            ),
            Table(
                ("Cleric level", "Spells"),
                (
                    (
                        "3",
                        "Command, Comprehend Languages, Detect Magic, Detect Thoughts, Identify, Mind Spike",
                    ),
                    ("5", "Dispel Magic, Nondetection, Tongues"),
                    ("7", "Arcane Eye, Banishment, Confusion"),
                    ("9", "Legend Lore, Scrying, Synaptic Static"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you reach a Cleric level specified in the Knowledge Domain Spells table, you thereafter always have the listed spells prepared."
        return description


class MindMagic(Feature):
    def __init__(self):
        super().__init__(
            name="Mind Magic",
            origin="Knowledge Domain Cleric Level 3",
            activation=FeatureActivation(action_type=ActionType.ACTION),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Cost", "One use of Channel Divinity"),
                    (
                        "Spell",
                        "One Divination spell from the Knowledge Domain Spells table that you have prepared",
                    ),
                    (
                        "Effect",
                        "Cast it as part of the action, without expending a spell slot or needing Material components",
                    ),
                )
            ),
            Table(
                ("Cleric level", "Divination spells"),
                (
                    (
                        "3",
                        "Comprehend Languages, Detect Magic, Detect Thoughts, Identify, Mind Spike",
                    ),
                    ("5", "Tongues"),
                    ("7", "Arcane Eye"),
                    ("9", "Legend Lore, Scrying"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "As a Magic action, you can expend one use of your Channel Divinity to manifest your magical knowledge. Choose one spell from the Divination school on the Knowledge Domain Spells table that you have prepared. As part of that action, you cast that spell without expending a spell slot or needing Material components."
        return description


class UnfetteredMind(Feature):
    def __init__(self):
        super().__init__(
            name="Unfettered Mind",
            origin="Knowledge Domain Cleric Level 6",
            activation=FeatureActivation(range="60 Feet"),
            usage_tags=["buff", "utility"],
        )

    def apply(self, ledger_writer: LedgerWriter):
        # Intelligence, or - if already proficient - the first ability that isn't.
        SavingThrowProficiencyOrAlternative(
            Ability.INTELLIGENCE,
            [
                Ability.STRENGTH,
                Ability.DEXTERITY,
                Ability.CONSTITUTION,
                Ability.WISDOM,
                Ability.CHARISMA,
            ],
        ).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Telepathy",
                        "60 feet; contact a number of creatures at once equal to your Wisdom modifier (minimum of one)",
                    ),
                    (
                        "Saving throws",
                        "Proficiency in Intelligence saves, or, if you already have it, in one ability's saves you lack",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain telepathy out to 60 feet. When you use this telepathy, you can simultaneously contact a number of creatures equal to your Wisdom modifier (minimum of one).\n"
            "Additionally, you gain proficiency in Intelligence saving throws. If you already have this proficiency, you instead gain saving throw proficiency with one ability in which you lack it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE


class DivineForeknowledge(Feature):
    def __init__(self):
        super().__init__(
            name="Divine Foreknowledge",
            origin="Knowledge Domain Cleric Level 17",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
            ),
            usage_tags=["buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Magically expand your mind to the future."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Duration", "1 hour"),
                    ("Effect", "Advantage on D20 Tests"),
                    (
                        "Restore",
                        "Expend a level 6+ spell slot (no action required) to regain the use",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "As a Bonus Action, you magically expand your mind to the future. For 1 hour, you have Advantage on D20 Tests. Once you use this feature, you can't use it again until you finish a Long Rest. You can also restore your use of this feature by expending a level 6+ spell slot (no action required)."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class ClericKnowledgeLevel3(class_builder.SubclassLevel3):
    skill_proficiency_and_expertise_1: Skill
    skill_proficiency_and_expertise_2: Skill

    def add_features(
        self,
        data: Grants,
    ) -> None:

        additional_ruling = "As a Magic action, you can expend one use of your Channel Divinity to cast this spell. As part of that action, you cast that spell without expending a spell slot or needing Material components."

        data.add_spell(Spells.Command)
        data.add_spell(
            Spells.ComprehendLanguages,
            additional_ruling=additional_ruling,
        )
        data.add_spell(Spells.DetectMagic, additional_ruling=additional_ruling)
        data.add_spell(Spells.DetectThoughts, additional_ruling=additional_ruling)
        data.add_spell(Spells.Identify, additional_ruling=additional_ruling)
        data.add_spell(Spells.MindSpike, additional_ruling=additional_ruling)

        data.add_feature(
            MindMagic(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(
            BlessingsOfKnowledge(
                self.skill_proficiency_and_expertise_1,
                self.skill_proficiency_and_expertise_2,
            )
        )


@attr.dataclass
class ClericKnowledgeLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        additional_ruling = "As a Magic action, you can expend one use of your Channel Divinity to cast this spell. As part of that action, you cast that spell without expending a spell slot or needing Material components."

        data.add_spell(Spells.DispelMagic)
        data.add_spell(Spells.Nondetection)
        data.add_spell(
            Spells.Tongues,
            additional_ruling=additional_ruling,
        )


@attr.dataclass
class ClericKnowledgeLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(UnfetteredMind())


@attr.dataclass
class ClericKnowledgeLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        additional_ruling = "As a Magic action, you can expend one use of your Channel Divinity to cast this spell. As part of that action, you cast that spell without expending a spell slot or needing Material components."

        data.add_spell(
            Spells.ArcaneEye,
            additional_ruling=additional_ruling,
        )
        data.add_spell(Spells.Banishment)
        data.add_spell(Spells.Confusion)


@attr.dataclass
class ClericKnowledgeLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        additional_ruling = "As a Magic action, you can expend one use of your Channel Divinity to cast this spell. As part of that action, you cast that spell without expending a spell slot or needing Material components."

        data.add_spell(
            Spells.LegendLore,
            additional_ruling=additional_ruling,
        )
        data.add_spell(
            Spells.Scrying,
            additional_ruling=additional_ruling,
        )
        data.add_spell(
            Spells.SynapticStatic,
        )


@attr.dataclass
class ClericKnowledgeLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DivineForeknowledge())


class ClericKnowledgeCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.KNOWLEDGE.value,
            skills=skills,
        )


class ClericKnowledgeMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.KNOWLEDGE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ClericSubclass.KNOWLEDGE,
    character_class=CharacterClass.CLERIC,
    args_class=ClericKnowledgeCustomStarterClassArgs,
    levels={
        3: ClericKnowledgeLevel3,
        5: ClericKnowledgeLevel5,
        6: ClericKnowledgeLevel6,
        7: ClericKnowledgeLevel7,
        9: ClericKnowledgeLevel9,
        17: ClericKnowledgeLevel17,
    },
)
