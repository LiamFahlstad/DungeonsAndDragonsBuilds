from typing import Optional
from rules.damage import DamageType
from content.classes.ranger import primal_companions
from content.classes.ranger.primal_companions import CompanionType
from engine.features.feature import Feature, FeatureActivation, FeatureTarget
from engine.creatures.combatants import ExtendedCombatantData
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, StatBlock
from engine.spells.summons import (
    OnZeroHp,
    SummonContext,
    SummonLifetime,
    SummonSpec,
    WhenFull,
)
import attr
from content.classes import class_builder
from content.classes.ranger.ranger import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass, CharacterClass
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick


def _primal_beast_choice(companion_type: CompanionType, damage_type: DamageType) -> str:
    """'Beast of the Land (Piercing)'; just 'Beast of the Sky', whose Strike
    has one damage type."""
    if len(primal_companions.ALLOWED_STRIKE_DAMAGE_TYPES[companion_type]) == 1:
        return companion_type.value
    return f"{companion_type.value} ({damage_type.value})"


# Each summon choice: the stat block and its Beast's Strike damage type.
PRIMAL_BEAST_CHOICES: dict[str, tuple[CompanionType, DamageType]] = {
    _primal_beast_choice(companion_type, damage_type): (companion_type, damage_type)
    for companion_type, damage_types in (
        primal_companions.ALLOWED_STRIKE_DAMAGE_TYPES.items()
    )
    for damage_type in damage_types
}


def _primal_beast_choices(character: CharacterView) -> list[str]:
    return list(PRIMAL_BEAST_CHOICES)


class PrimalCompanion(Feature):
    def __init__(
        self, companion_type: CompanionType, damage_type: Optional[DamageType] = None
    ):
        self.companion_type = companion_type
        self.damage_type = damage_type
        super().__init__(
            name="Primal Companion",
            origin="Beast Master Ranger Level 3",
            activation=FeatureActivation(range="5 Feet"),
            usage_tags=["summon"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Summon a primal beast: a Beast of the Land, Sea or Sky (all three stat blocks below). Pick a fitting animal; it bears primal markings."
            ),
            Facts(
                (
                    (
                        "In combat",
                        "Acts on your turn. It moves and uses its Reaction on its own, but its only action is Dodge unless you take a Bonus Action to command it to take an action from its stat block or another action. If you have the Incapacitated condition, it acts on its own and isn't limited to Dodge.",
                    ),
                    (
                        "Beast's Strike",
                        "When you take the Attack action, give up one of your attacks to command it to take the Beast's Strike action",
                    ),
                    (
                        "Revive",
                        "Magic action: touch it within 1 hour of its death and expend a spell slot. It returns to life after 1 minute with all its Hit Points.",
                    ),
                    (
                        "Replace",
                        "When you finish a Long Rest, summon a different beast (choose its stat block and look) in an unoccupied space within 5 feet; the old one vanishes",
                    ),
                )
            ),
            *self.stat_blocks(character),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You magically summon a primal beast, which draws strength from your bond with nature. Choose its stat block: Beast of the Land, Beast of the Sea or Beast of the Sky. You also determine the kind of animal it is, choosing a kind appropriate for the stat block. Whatever beast you choose, it bears primal markings indicating its supernatural origin.\n"
            "    * The Beast in Combat: In Combat, the beast acts during your turn. It can move and use its Reaction on its own, but the only action it takes is the Dodge action unless you take a Bonus Action to command it to take an action in its stat block or some other action. You can also sacrifice one of your attacks when you take the Attack action to command the beast to take the Beast's Strike action. If you have the Incapacitated condition, the beast acts on its own and isn't limited to the dodge action.\n"
            "    * Restoring or Replacing the Beast: If the beast has died within the last hour, you can take a Magic action to touch it and expend a spell slot. The beast returns to life after 1 minute with all its Hit Points restored.\n"
            "   Whenever you finish a Long Rest, you can summon a different primal beast, which appears in an unoccupied space within 5 feet of you. You choose its stat block and appearance. If you already have a beast from this feature, the old one vanishes when the new one appears.\n"
            "\nAll three Beast stat blocks are below so you can switch on a Long Rest without regenerating this sheet:\n"
        )
        return description

    def stat_blocks(self, character: CharacterView) -> list[StatBlock]:
        return primal_companions.primal_companion_stat_blocks(
            character, self.companion_type, self.damage_type
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def summons(self, character: CharacterView) -> list[SummonSpec]:
        return [
            SummonSpec(
                name=self.name,
                build=self._build_summon,
                # "Choose its stat block: Beast of the Land, Beast of the Sea
                # or Beast of the Sky", and the Strike's damage type "when
                # summoned".
                choices=_primal_beast_choices,
                choice_label="Primal Beast",
                # "If you already have a beast from this feature, the old one
                # vanishes when the new one appears."
                when_full=WhenFull.REPLACES,
                # It doesn't end on a Long Rest; a different one can be
                # summoned then.
                lifetime=SummonLifetime.UNTIL_DISMISSED,
                # "If the beast has died within the last hour, you can ...
                # expend a spell slot. The beast returns to life".
                on_zero_hp=OnZeroHp.DIES,
                # "In Combat, the beast acts during your turn" (the default
                # SummonTurn). It costs nothing (the default costs): it's
                # summoned at the end of a Long Rest.
            )
        ]

    def _build_summon(
        self, character: CharacterView, ctx: SummonContext
    ) -> ExtendedCombatantData:
        # None is the build's own beast.
        if ctx.choice is None:
            companion_type, damage_type = self.companion_type, self.damage_type
        else:
            companion_type, damage_type = PRIMAL_BEAST_CHOICES[ctx.choice]
        return primal_companions.build_primal_companion(
            companion_type, character, damage_type
        )


class ExceptionalTraining(Feature):
    def __init__(self):
        super().__init__(
            name="Exceptional Training",
            origin="Beast Master Ranger Level 7",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Bonus Action",
                        "When you command your beast to take an action, also command it to Dash, Disengage, Dodge or Help with its Bonus Action",
                    ),
                    (
                        "Force damage",
                        "When it hits with an attack roll and deals damage, it can deal Force damage or its normal type (your choice)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you take a Bonus Action to command your Primal Companion beast to take an action, you can also command it to take the Dash, Disengage, Dodge, or Help action using its Bonus Action.\n"
            "In addition, whenever it hits with an attack roll and deals damage, it can deal your choice of Force damage or its normal damage type."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class BestialFury(Feature):
    def __init__(self):
        super().__init__(
            name="Bestial Fury",
            origin="Beast Master Ranger Level 11",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Beast's Strike",
                        "When you command it, the beast can use it twice",
                    ),
                    (
                        "Hunter's Mark",
                        "The first time each turn it hits a creature marked by your Hunter's Mark, it deals extra Force damage equal to the spell's bonus damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you command your Primal Companion beast to take the Beast's Strike action, the beast can use it twice.\n"
            "In addition, the first time each turn it hits a creature under the effect of your Hunter's Mark spell, the beast deals extra Force damage equal to the bonus damage of that spell."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class ShareSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Share Spells",
            origin="Beast Master Ranger Level 15",
            activation=FeatureActivation(range="30 Feet"),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You cast a spell targeting yourself"),
                    (
                        "Effect",
                        "The spell can also affect your Primal Companion beast",
                    ),
                    ("Range", "The beast is within 30 feet of you"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you cast a spell targeting yourself, you can also affect your Primal Companion beast with the spell if the beast is within 30 feet of you."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


@attr.dataclass
class RangerBeastMasterLevel3(class_builder.SubclassLevel3):
    companion_type: CompanionType
    damage_type: Optional[DamageType] = None

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            PrimalCompanion(
                companion_type=self.companion_type,
                damage_type=self.damage_type,
            )
        )


@attr.dataclass
class RangerBeastMasterLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ExceptionalTraining(),
            extends=PrimalCompanion,
        )


@attr.dataclass
class RangerBeastMasterLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            BestialFury(),
            extends=PrimalCompanion,
        )


@attr.dataclass
class RangerBeastMasterLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ShareSpells(),
            extends=PrimalCompanion,
        )


class RangerBeastMasterCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass.BEAST_MASTER.value,
            skills=skills,
        )


class RangerBeastMasterMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass.BEAST_MASTER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RangerSubclass.BEAST_MASTER,
    character_class=CharacterClass.RANGER,
    args_class=RangerBeastMasterCustomStarterClassArgs,
    levels={
        3: RangerBeastMasterLevel3,
        7: RangerBeastMasterLevel7,
        11: RangerBeastMasterLevel11,
        15: RangerBeastMasterLevel15,
    },
)
