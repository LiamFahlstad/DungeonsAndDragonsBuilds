from content.classes.class_proficiencies import CLASS_SKILL_CHOICES
from rules.classes import CharacterClass
from rules.abilities import Skill
from engine.features.feature import (
    Feature,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureTrigger,
)
from engine.features.improvements import SkillProficiencyChoice
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.character_sources import SpellSource
from engine.character.known_spells import FeatureSpell
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph
from engine.spells.spell_list import SpellPick
from typing import Annotated, Optional
import attr
from content.classes import class_builder
from content.classes.cleric.cleric import (
    ClericMulticlassBuilder,
    ClericCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ClericSubclass
from content.classes.cleric import cleric_features
from content.spells import lists, spell_classes as Spells


class ModifyMagic(Feature):
    def __init__(self):
        super().__init__(
            name="Modify Magic",
            origin="Arcana Domain Cleric Level 3",
            usage_tags=["buff", "control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "When you cast a spell, expend one use of your Channel Divinity (no action required) to change the spell in one of these ways."
            ),
            Option(
                "Fortifying Spell",
                (
                    Facts(
                        (
                            ("Target", "One target of the spell"),
                            (
                                "Effect",
                                "It gains Temporary Hit Points equal to 2d8 + your Cleric level",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Tenacious Spell",
                (
                    Facts(
                        (
                            (
                                "Trigger",
                                "The spell forces a saving throw, and a creature you can see succeeds on it",
                            ),
                            (
                                "Effect",
                                "Roll 1d6 and subtract the number rolled from that target's first saving throw against the spell's effect",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can use your Channel Divinity to alter your spells as you cast them. When you cast a spell, you can expend one use of your Channel Divinity and change the spell in one of the following ways (no action required).\n"
            "    * Fortifying Spell: One target of the spell gains a number of Temporary Hit Points equal to 2d8 plus your Cleric level.\n"
            "    * Tenacious Spell: When you cast a spell that forces a creature to make a saving throw, and a creature you can see succeeds on that saving throw, roll 1d6 and subtract the number rolled from the target's first saving throw against the spell's effect."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE


class StudentOfArcana(Feature):
    SKILL_POOL = [Skill.ARCANA] + [
        skill
        for skill in CLASS_SKILL_CHOICES[CharacterClass.CLERIC][0]
        if skill != Skill.ARCANA
    ]

    def __init__(self, skill: Skill, cantrip_1: SpellPick, cantrip_2: SpellPick):
        super().__init__(
            name="Student of Arcana",
            origin="Arcana Domain Cleric Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._skill = skill
        self._cantrip_1 = cantrip_1
        self._cantrip_2 = cantrip_2
        self._proficiency_choice = SkillProficiencyChoice(
            [skill],
            self.SKILL_POOL,
            count=1,
            error_prefix="Student of Arcana",
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._proficiency_choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Magical Knowledge", f"Proficiency in {self._skill.value}"),
                    (
                        "Cantrips",
                        f"Two Wizard cantrips: {self._cantrip_1.rules.name} and {self._cantrip_2.rules.name}. Whenever you gain a Cleric level, you can replace one with another Wizard cantrip.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the following benefits.\n"
            f"    * Magical Knowledge: You gain proficiency in the Arcana skill or one skill of your choice from the skills available to Clerics at level 1. You chose {self._skill.value}.\n"
            f"    * Cantrips: You learn two Wizard cantrips of your choice. Whenever you gain a Cleric level, you can replace one of these cantrips with another Wizard cantrip. You chose {self._cantrip_1.rules.name} and {self._cantrip_2.rules.name}."
        )
        return description


class DispellingRecovery(Feature):
    def __init__(self):
        super().__init__(
            name="Dispelling Recovery",
            origin="Arcana Domain Cleric Level 6",
            usage_tags=["utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.SHORT_OR_LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-rest box is in the panel below.
        return [
            Paragraph("Follow up healing or curing magic with a free Dispel Magic."),
            Facts(
                (
                    (
                        "Trigger",
                        "Immediately after you cast a spell with a spell slot that restores Hit Points to a creature or ends a condition on a creature",
                    ),
                    (
                        "Effect",
                        "Cast Dispel Magic as part of that action, Bonus Action or Reaction, without expending a spell slot",
                    ),
                    (
                        "Restore",
                        "Expend one use of Channel Divinity (no action required)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Immediately after you cast a spell with a spell slot that restores Hit Points to a creature or ends a condition on a creature, you can cast Dispel Magic as part of that action, Bonus Action, or Reaction, and without expending a spell slot.\n"
            "Once you use this feature, you can't use it again until you finish a Short or Long Rest. You also restore your use of it by expending one use of Channel Divinity (no action required)."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE


class MagicalMastery(Feature):
    def __init__(self, spells: list[SpellPick]):
        super().__init__(
            name="Magical Mastery",
            origin="Arcana Domain Cleric Level 17",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._spells = list(spells)

    def granted_spells(self) -> list[FeatureSpell]:
        return [
            FeatureSpell(spell, source=SpellSource.CHOSEN) for spell in self._spells
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Spells",
                        f"Four Wizard spells, one each of levels 6, 7, 8 and 9, always prepared: {', '.join(spell.rules.name for spell in self._spells)}",
                    ),
                    (
                        "Replace",
                        "Whenever you gain a Cleric level, replace one with another Wizard spell of the same level",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = f"You learn four Wizard spells, one from each of levels 6, 7, 8, and 9. You thereafter always have those spells prepared. Whenever you gain a Cleric level, you can replace one of these spells with another Wizard spell of the same level. You chose {', '.join(spell.rules.name for spell in self._spells)}."
        return description


@attr.dataclass
class ClericArcanaLevel3(class_builder.SubclassLevel3):
    skill: Skill
    cantrip_1: Annotated[SpellPick, lists.WIZARD[0]]
    cantrip_2: Annotated[SpellPick, lists.WIZARD[0]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.DetectMagic)
        data.add_spell(Spells.MagicMissile)
        data.add_spell(Spells.MagicWeapon)
        data.add_spell(Spells.NystulsMagicAura)
        data.add_feature(
            ModifyMagic(),
            extends=cleric_features.ChannelDivinity,
        )
        data.add_feature(StudentOfArcana(self.skill, self.cantrip_1, self.cantrip_2))
        data.add_cantrip(self.cantrip_1, source=SpellSource.CHOSEN)
        data.add_cantrip(self.cantrip_2, source=SpellSource.CHOSEN)


@attr.dataclass
class ClericArcanaLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Counterspell)
        data.add_spell(Spells.DispelMagic)


@attr.dataclass
class ClericArcanaLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DispellingRecovery())


@attr.dataclass
class ClericArcanaLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)
        data.add_spell(Spells.LeomundsSecretChest)


@attr.dataclass
class ClericArcanaLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.BigbysHand)
        data.add_spell(Spells.TeleportationCircle)


@attr.dataclass
class ClericArcanaLevel17(class_builder.SubclassLevel17):
    spell_6: Annotated[SpellPick, lists.WIZARD[6]]
    spell_7: Annotated[SpellPick, lists.WIZARD[7]]
    spell_8: Annotated[SpellPick, lists.WIZARD[8]]
    spell_9: Annotated[SpellPick, lists.WIZARD[9]]

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            MagicalMastery([self.spell_6, self.spell_7, self.spell_8, self.spell_9])
        )


class ClericArcanaCustomStarterClassArgs(ClericCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ClericSubclass.ARCANA.value,
            skills=skills,
        )


class ClericArcanaMulticlassBuilder(ClericMulticlassBuilder):

    def __init__(
        self,
        cleric_level_features: class_builder.BaseClassLevelFeatures,
        cleric_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            cleric_level_features=cleric_level_features,
            cleric_level=cleric_level,
            subclass=ClericSubclass.ARCANA.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ClericSubclass.ARCANA,
    character_class=CharacterClass.CLERIC,
    args_class=ClericArcanaCustomStarterClassArgs,
    levels={
        3: ClericArcanaLevel3,
        5: ClericArcanaLevel5,
        6: ClericArcanaLevel6,
        7: ClericArcanaLevel7,
        9: ClericArcanaLevel9,
        17: ClericArcanaLevel17,
    },
)
