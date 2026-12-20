from typing import Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.cleric_base import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass
from rules.abilities import Skill
from character_content.features.subclass_features.cleric import (
    cleric_knowledge_features,
)
from character_content.features.class_features.cleric import cleric_features
from character_content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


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
            cleric_knowledge_features.MindMagic(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(
            cleric_knowledge_features.BlessingsOfKnowledge(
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
        data.add_feature(cleric_knowledge_features.UnfetteredMind())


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
        data.add_feature(cleric_knowledge_features.DivineForeknowledge())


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
