from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.ClericBase import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from model.grants import Grants
from core.definitions import ClericSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Cleric import ClericKnowledgeFeatures
from CharacterContent.Features.ClassFeatures.Cleric import ClericFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class ClericKnowledgeLevel3(ClassBuilder.SubclassLevel3):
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
            ClericKnowledgeFeatures.MindMagic(), extends=ClericFeatures.ChannelDivinity
        )
        data.add_feature(
            ClericKnowledgeFeatures.BlessingsOfKnowledge(
                self.skill_proficiency_and_expertise_1,
                self.skill_proficiency_and_expertise_2,
            )
        )


@attr.dataclass
class ClericKnowledgeLevel5(ClassBuilder.SubclassLevel5):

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
class ClericKnowledgeLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericKnowledgeFeatures.UnfetteredMind())


@attr.dataclass
class ClericKnowledgeLevel7(ClassBuilder.SubclassLevel7):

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
class ClericKnowledgeLevel9(ClassBuilder.SubclassLevel9):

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
class ClericKnowledgeLevel17(ClassBuilder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ClericKnowledgeFeatures.DivineForeknowledge())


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
        cleric_level_features: ClassBuilder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.KNOWLEDGE.value,
            replace_spells=replace_spells,
        )
