from typing import Optional

import attr

from CharacterContent.Classes.BaseClasses import ClassBuilder
from CharacterContent.Classes.BaseClasses.DruidBase import (
    DruidCustomStarterClassArgs,
    DruidMulticlassBuilder,
)
from model.grants import Grants
from core.definitions import DruidSubclass, Skill
from CharacterContent.Features.SubClassFeatures.Druid import DruidStarsFeatures
from CharacterContent.Features.ClassFeatures.Druid import DruidFeatures
from CharacterContent.Spells import SpellClasses as Spells
from model.content.spell_list import SpellPick


@attr.dataclass
class DruidStarsLevel3(ClassBuilder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidStarsFeatures.StarMap())
        data.add_feature(
            DruidStarsFeatures.StarryForm(), extends=DruidFeatures.WildShape
        )
        data.add_spell(Spells.Guidance, source="Star Map")
        data.add_spell(Spells.GuidingBolt, source="Star Map")


@attr.dataclass
class DruidStarsLevel6(ClassBuilder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DruidStarsFeatures.CosmicOmen())


@attr.dataclass
class DruidStarsLevel10(ClassBuilder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidStarsFeatures.TwinklingConstellations(),
            extends=DruidStarsFeatures.StarryForm,
        )


@attr.dataclass
class DruidStarsLevel14(ClassBuilder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            DruidStarsFeatures.FullOfStars(), extends=DruidStarsFeatures.StarryForm
        )


class DruidStarsCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass.STARS.value,
            skills=skills,
        )


class DruidStarsMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: ClassBuilder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass.STARS.value,
            replace_spells=replace_spells,
        )
