from rules.creatures import Sense
from engine.features.feature import (
    RegainedOn,
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
)
from engine.features.improvements import GrantSense
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.sorcerer.sorcerer import (
    SorcererMulticlassBuilder,
    SorcererCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import SorcererSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.sorcerer import sorcerer_features
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class ShadowSpells(Feature):
    def __init__(self):
        super().__init__(name="Shadow Spells", origin="Shadow Sorcerer Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Sorcerer level shown, you always have these spells prepared."
            ),
            Table(
                ("Sorcerer level", "Spells"),
                (
                    ("3", "Bane, Darkness, Inflict Wounds, Pass without Trace"),
                    ("5", "Hunger of Hadar, Nondetection"),
                    ("7", "Greater Invisibility, Phantasmal Killer"),
                    ("9", "Contagion, Creation"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach a Sorcerer level specified in the Shadow Spells table, you thereafter always have the listed spells prepared.\n"
            "Shadow Spells\n"
            "Sorcerer Level	Spells\n"
            "3	Bane, Darkness, Inflict Wounds, Pass Without Trace\n"
            "5	Hunger of Hadar, Nondetection\n"
            "7	Greater Invisibility, Phantasmal Killer\n"
            "9	Contagion, Creation"
        )
        return description


class PowerOfShadow(Feature):
    def __init__(self):
        super().__init__(
            name="Power of Shadow",
            origin="Shadow Sorcerer Level 3",
            usage_tags=["buff", "utility"],
        )
        self._senses = [
            GrantSense(Sense.DARKVISION, 120),
            GrantSense(Sense.BLINDSIGHT, 10),
        ]

    def apply(self, ledger_writer: LedgerWriter):
        for sense in self._senses:
            sense.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Eyes of the Dark",
                        "Darkvision 120 feet and Blindsight 10 feet. You see normally through Darkness created by your spells.",
                    ),
                    (
                        "Strength of the Grave",
                        "If you would drop to 0 Hit Points and not die outright, make a Charisma save (DC 5 + the damage taken). On a success, your Hit Points become Charisma modifier + Sorcerer level instead. Once per Long Rest after a success.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the following benefits.\n"
            "Eyes of the Dark. You have Darkvision with a range of 120 feet and Blindsight with a range of 10 feet. In addition, if a spell you cast creates an area of Darkness, you can see normally through that spell’s Darkness.\n"
            "Strength of the Grave. If you would drop to 0 Hit Points and not die outright, you can make a Charisma saving throw (DC 5 plus the damage taken). On a successful save, your Hit Points instead change to a number equal to your Charisma modifier plus your Sorcerer level. After you succeed on this save, you can’t use this benefit again until you finish a Long Rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class BeastsOfIllOmen(Feature):
    def __init__(self):
        super().__init__(
            name="Beasts of Ill Omen",
            origin="Shadow Sorcerer Level 6",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Call forth a howling beast of shadow."),
            Facts(
                (
                    ("Cost", "3 Sorcery Points"),
                    (
                        "Spell",
                        "Cast Summon Beast as a Bonus Action, without a spell slot, preparation or Material components",
                    ),
                    (
                        "Ill Omen",
                        "Enemies within 5 feet of the beast have Disadvantage on saves against your spells",
                    ),
                    (
                        "No Concentration",
                        "When you cast it, you can drop its Concentration: it then lasts 1 minute and ends early if you cast it again",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can call forth a howling creature of shadow to hound your foes. You can spend 3 Sorcery Points to cast Summon Beast as a Bonus Action without expending a spell slot, without preparing the spell, and without Material components. The summoned creature appears as a beast made of shadow, and enemies within 5 feet of the summoned creature have Disadvantage on saving throws against spells you cast.\n"
            "Whenever you cast the spell, you can modify it so that it doesn’t require Concentration. If you do so, the spell’s duration becomes 1 minute for that casting, and the spell ends early if you cast the spell again."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class ShadowWalk(Feature):
    def __init__(self):
        super().__init__(
            name="Shadow Walk",
            origin="Shadow Sorcerer Level 14",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Requirement", "You're in Dim Light or Darkness"),
                    (
                        "Effect",
                        "Teleport up to 120 feet to an unoccupied space you can see that's also in Dim Light or Darkness",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "While you are in Dim Light or Darkness, you can take a Bonus Action to teleport up to 120 feet to an unoccupied space you can see that is also in Dim Light or Darkness."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class UmbralForm(Feature):
    def __init__(self):
        super().__init__(
            name="Umbral Form",
            origin="Shadow Sorcerer Level 18",
            usage_tags=["buff", "utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Adopt a shadowy form."),
            Facts(
                (
                    ("Trigger", "You use Innate Sorcery"),
                    (
                        "Duration",
                        "While Innate Sorcery is active, or until you end it (no action required)",
                    ),
                    (
                        "Recharge",
                        "Once per Long Rest, or spend 6 Sorcery Points (no action required) to restore it",
                    ),
                    (
                        "Incorporeal Movement",
                        "Move through creatures and objects as Difficult Terrain; take 1d10 Force damage if you end your turn inside one",
                    ),
                    (
                        "Shadow Resilience",
                        "Resistance to all damage except Force and Radiant",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you use Innate Sorcery, you can adopt a shadowy form, gaining the benefits below while your Innate Sorcery is active or until you end the form (no action required). Once you use this feature, you can’t use it again until you finish a Long Rest unless you spend 6 Sorcery Points (no action required) to restore your use of it.\n"
            "Incorporeal Movement. You can move through creatures and objects as if they were Difficult Terrain, but you take 1d10 Force damage if you end your turn inside a creature or an object.\n"
            "Shadow Resilience. You have Resistance to all damage except Force and Radiant damage."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class SorcererShadowLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ShadowSpells())
        data.add_spell(Spells.Bane)
        data.add_spell(Spells.Darkness)
        data.add_spell(Spells.InflictWounds)
        data.add_spell(Spells.PassWithoutTrace)
        data.add_feature(PowerOfShadow())


@attr.dataclass
class SorcererShadowLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.HungerOfHadar)
        data.add_spell(Spells.Nondetection)


@attr.dataclass
class SorcererShadowLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BeastsOfIllOmen())


@attr.dataclass
class SorcererShadowLevel7(class_builder.SubclassLevel7):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GreaterInvisibility)
        data.add_spell(Spells.PhantasmalKiller)


@attr.dataclass
class SorcererShadowLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Contagion)
        data.add_spell(Spells.Creation)


@attr.dataclass
class SorcererShadowLevel14(class_builder.SubclassLevel14):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ShadowWalk())


@attr.dataclass
class SorcererShadowLevel18(class_builder.SubclassLevel18):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            UmbralForm(),
            extends=sorcerer_features.InnateSorcery,
        )


class SorcererShadowCustomStarterClassArgs(SorcererCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=SorcererSubclass.SHADOW.value,
            skills=skills,
        )


class SorcererShadowMulticlassBuilder(SorcererMulticlassBuilder):

    def __init__(
        self,
        sorcerer_level_features: class_builder.BaseClassLevelFeatures,
        sorcerer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            sorcerer_level_features=sorcerer_level_features,
            sorcerer_level=sorcerer_level,
            subclass=SorcererSubclass.SHADOW.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=SorcererSubclass.SHADOW,
    character_class=CharacterClass.SORCERER,
    args_class=SorcererShadowCustomStarterClassArgs,
    levels={
        3: SorcererShadowLevel3,
        5: SorcererShadowLevel5,
        6: SorcererShadowLevel6,
        7: SorcererShadowLevel7,
        9: SorcererShadowLevel9,
        14: SorcererShadowLevel14,
        18: SorcererShadowLevel18,
    },
)
