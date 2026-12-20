from typing import Annotated, Optional

import attr

from character_content.classes.base_classes import class_builder
from character_content.classes.base_classes.fighter_base import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import FighterSubclass
from rules.abilities import Skill
from character_content.features.class_features.fighter import fighter_features
from character_content.features.subclass_features.fighter import (
    fighter_arcane_archer_features,
)
from character_content.features.subclass_features.fighter.fighter_arcane_archer_features import (
    ARCANE_ARCHER_LORE_CANTRIPS,
    ArcaneShotOption,
)
from engine.spells.spell_list import SpellPick


@attr.dataclass
class FighterArcaneArcherLevel3(class_builder.SubclassLevel3):
    cantrip: Annotated[SpellPick, ARCANE_ARCHER_LORE_CANTRIPS]
    arcane_shot_option_1: ArcaneShotOption
    arcane_shot_option_2: ArcaneShotOption
    # Arcana and Nature, or a Fighter skill in place of each one you already have.
    skill_1: Skill = Skill.ARCANA
    skill_2: Skill = Skill.NATURE

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            fighter_arcane_archer_features.ArcaneArcherLore(
                self.cantrip, self.skill_1, self.skill_2
            )
        )
        arcane_shot = fighter_arcane_archer_features.ArcaneShot()
        data.add_feature(self.arcane_shot_option_1, extends=arcane_shot)
        data.add_feature(self.arcane_shot_option_2, extends=arcane_shot)
        data.add_feature(arcane_shot)


@attr.dataclass
class FighterArcaneArcherLevel7(class_builder.SubclassLevel7):
    arcane_shot_option: ArcaneShotOption

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            self.arcane_shot_option, extends=fighter_arcane_archer_features.ArcaneShot
        )
        data.add_feature(fighter_arcane_archer_features.CurvingShot())
        data.add_feature(fighter_arcane_archer_features.MagicalAmmunition())


@attr.dataclass
class FighterArcaneArcherLevel10(class_builder.SubclassLevel10):
    arcane_shot_option: ArcaneShotOption

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            self.arcane_shot_option, extends=fighter_arcane_archer_features.ArcaneShot
        )
        data.add_feature(
            fighter_arcane_archer_features.EverReadyShot(),
            extends=fighter_arcane_archer_features.ArcaneShot,
        )


@attr.dataclass
class FighterArcaneArcherLevel15(class_builder.SubclassLevel15):
    arcane_shot_option: ArcaneShotOption

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            self.arcane_shot_option, extends=fighter_arcane_archer_features.ArcaneShot
        )
        data.add_feature(
            fighter_arcane_archer_features.IndomitableTeleport(),
            extends=fighter_features.Indomitable,
        )


@attr.dataclass
class FighterArcaneArcherLevel18(class_builder.SubclassLevel18):
    arcane_shot_option: ArcaneShotOption

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            self.arcane_shot_option, extends=fighter_arcane_archer_features.ArcaneShot
        )
        data.add_feature(fighter_arcane_archer_features.MasterfulShots())


class FighterArcaneArcherCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass.ARCANE_ARCHER.value,
            skills=skills,
        )


class FighterArcaneArcherMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass.ARCANE_ARCHER.value,
            replace_spells=replace_spells,
        )
