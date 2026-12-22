from content.classes.cleric.cleric_features import ChannelDivinity
from engine.features.combat_adjustments import (
    AddHealing,
    Adjustment,
    Applies,
    MaximizeDice,
    Rows,
    Spells as SpellFilter,
)
from combat_effects.combat_effect import CombatEffect
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureTrigger,
)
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


class DiscipleOfLife(Feature):
    def __init__(self):
        super().__init__(
            name="Disciple of Life",
            origin="Life Domain Cleric Level 3",
            trigger=FeatureTrigger.ON_CAST,
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "A spell you cast with a spell slot restores Hit Points to a creature",
                    ),
                    (
                        "Effect",
                        "It regains an extra 2 + the slot's level Hit Points, on the turn you cast the spell",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When a spell you cast with a spell slot restores Hit Points to a creature, that creature regains additional Hit Points on the turn you cast the spell. The additional Hit Points equal 2 plus the spell slot's level."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It changes the healing spells it applies to.
        return []

    def combat_adjustments(self, character: CharacterView) -> tuple[Adjustment, ...]:
        # A healing spell cast with a slot, as it's cast (not a later turn's
        # row): 2 + the slot's level more.
        with_slot = SpellFilter(min_level=1, with_slot=True)
        more = AddHealing(2, per_slot_level=1)
        return (Adjustment(Applies(spells=with_slot, heals=True), (more,)),)


class LifeDomainSpells(Feature):
    def __init__(self):
        super().__init__(name="Life Domain Spells", origin="Life Domain Cleric Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Cleric level shown, you always have these spells prepared."
            ),
            Table(
                ("Cleric level", "Spells"),
                (
                    ("3", "Aid, Bless, Cure Wounds, Lesser Restoration"),
                    ("5", "Mass Healing Word, Revivify"),
                    ("7", "Aura of Life, Death Ward"),
                    ("9", "Greater Restoration, Mass Cure Wounds"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your connection to this divine domain ensures you always have certain spells ready. When you reach a Cleric level specified in the Life Domain Spells table, you thereafter always have the listed spells prepared."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Its spells are in the picker as spells.
        return []


class PreserveLife(Feature):
    def __init__(self):
        super().__init__(
            name="Preserve Life",
            origin="Life Domain Cleric Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION, range="30 Feet"
            ),
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Present your Holy Symbol to evoke healing energy."),
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Cost", "One use of Channel Divinity"),
                    ("Target", "Bloodied creatures within 30 feet (can include you)"),
                    (
                        "Heal",
                        "Five times your Cleric level Hit Points, divided among them",
                    ),
                    ("Limit", "No creature is healed above half its Hit Point maximum"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "As a Magic action, you present your Holy Symbol and expend a use of your Channel Divinity to evoke healing energy that can restore a number of Hit Points equal to five times your Cleric level. Choose Bloodied creatures within 30 feet of yourself (which can include you), and divide those Hit Points among them. This feature can restore a creature to no more than half its Hit Point maximum."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class BlessedHealer(Feature):
    def __init__(self):
        super().__init__(
            name="Blessed Healer",
            origin="Life Domain Cleric Level 6",
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You cast a spell with a spell slot that restores Hit Points to one or more creatures other than you",
                    ),
                    (
                        "Effect",
                        "Immediately after, you regain 2 + the slot's level Hit Points",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The healing spells you cast on others heal you as well. Immediately after you cast a spell with a spell slot that restores Hit Points to one or more creatures other than yourself, you regain Hit Points equal to 2 plus the spell slot's level."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class SupremeHealing(Feature):
    def __init__(self):
        super().__init__(
            name="Supreme Healing",
            origin="Life Domain Cleric Level 17",
            usage_tags=["heal"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Trigger",
                        "You'd roll dice to restore Hit Points with a spell or Channel Divinity",
                    ),
                    (
                        "Effect",
                        "Don't roll: use the highest number on each die (2d6 restores 12)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you would normally roll one or more dice to restore Hit Points to a creature with a spell or Channel Divinity, don't roll those dice for the healing; instead use the highest number possible for each die. For example, instead of restoring 2d6 Hit Points to a creature with a spell, you restore 12."
        return description

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # It changes the healing of spells and Channel Divinity.
        return []

    def combat_adjustments(self, character: CharacterView) -> tuple[Adjustment, ...]:
        # Every row that heals, later turns' too: its dice at their highest.
        applies = Applies(
            features=(ChannelDivinity,), spells=SpellFilter(), heals=True, rows=Rows.ALL
        )
        return (Adjustment(applies, (MaximizeDice(healing=True),)),)


@attr.dataclass
class ClericLifeLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Bless)
        data.add_spell(Spells.CureWounds)
        data.add_spell(Spells.Aid)
        data.add_spell(Spells.LesserRestoration)

        data.add_feature(PreserveLife(), extends=cleric_features.ChannelDivinity)
        data.add_feature(DiscipleOfLife())


@attr.dataclass
class ClericLifeLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.MassHealingWord)
        data.add_spell(Spells.Revivify)


@attr.dataclass
class ClericLifeLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BlessedHealer())


@attr.dataclass
class ClericLifeLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.AuraOfLife)
        data.add_spell(Spells.DeathWard)


@attr.dataclass
class ClericLifeLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterRestoration)
        data.add_spell(Spells.MassCureWounds)


@attr.dataclass
class ClericLifeLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SupremeHealing())


class ClericLifeCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.LIFE.value,
            skills=skills,
        )


class ClericLifeMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.LIFE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ClericSubclass.LIFE,
    character_class=CharacterClass.CLERIC,
    args_class=ClericLifeCustomStarterClassArgs,
    levels={
        3: ClericLifeLevel3,
        5: ClericLifeLevel5,
        6: ClericLifeLevel6,
        7: ClericLifeLevel7,
        9: ClericLifeLevel9,
        17: ClericLifeLevel17,
    },
)
