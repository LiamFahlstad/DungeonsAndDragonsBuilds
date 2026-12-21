from rules.damage import DamageType
from rules.abilities import Ability
from engine.features.feature import (
    RegainedOn,
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
)
from engine.features.improvements import DamageResistance
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.known_spells import FeatureSpell
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table, dc_formula
from content.spells import spell_classes as Spells
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.warlock.warlock import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass, CharacterClass
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick


class GreatOldOneSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Great Old One Spells", origin="Great Old One Patron Warlock Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Warlock level shown, you always have these spells prepared."
            ),
            Table(
                ("Warlock level", "Spells"),
                (
                    (
                        "3",
                        "Detect Thoughts, Dissonant Whispers, Phantasmal Force, Tasha's Hideous Laughter",
                    ),
                    ("5", "Clairvoyance, Hunger of Hadar"),
                    ("7", "Confusion, Summon Aberration"),
                    ("9", "Modify Memory, Telekinesis"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The magic of your patron ensures you always have certain spells ready; when you reach a Warlock level specified in the Great Old One Spells table, you thereafter always have the listed spells prepared."
        return description


class AwakenedMind(Feature):
    def __init__(self):
        super().__init__(
            name="Awakened Mind",
            origin="Great Old One Patron Warlock Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration="Minutes Equal to Warlock Level",
                range="30 Feet",
            ),
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Link your mind to another creature's."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Target", "One creature you can see within 30 feet"),
                    ("Range", "Charisma modifier miles (minimum 1 mile) between you"),
                    (
                        "Language",
                        "You each must mentally use a language the other knows",
                    ),
                    (
                        "Duration",
                        "Warlock level minutes; ends early if you connect with a different creature",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can form a telepathic connection between your mind and the mind of another. As a Bonus Action, choose one creature you can see within 30 feet of yourself. You and the chosen creature can communicate telepathically with each other while the two of you are within a number of miles of each other equal to your Charisma modifier (minimum of 1 mile). To understand each other, you each must mentally use a language the other knows.\n"
            "The telepathic connection lasts for a number of minutes equal to your Warlock level. It ends early if you use this feature to connect with a different creature."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.CREATURE


class PsychicSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Psychic Spells", origin="Great Old One Patron Warlock Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Damage",
                        "When you cast a Warlock spell that deals damage, you can change its damage type to Psychic",
                    ),
                    (
                        "Components",
                        "Cast Warlock Enchantment and Illusion spells without Verbal or Somatic components",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you cast a Warlock spell that deals damage, you can change its damage type to Psychic. In addition, when you cast a Warlock spell that is an Enchantment or Illusion, you can do so without Verbal or Somatic components."
        return description


class ClairvoyantCombatant(Feature):
    def __init__(self):
        super().__init__(
            name="Clairvoyant Combatant",
            origin="Great Old One Patron Warlock Level 6",
            usage_tags=["buff", "control"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.SHORT_OR_LONG_REST),
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.CHARISMA)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You form a telepathic bond with Awakened Mind"),
                    (
                        "Save",
                        f"Wisdom save against your spell save DC ({dc_formula(Ability.CHARISMA)})",
                    ),
                    (
                        "Failed",
                        "For the bond's duration, it has Disadvantage on attack rolls against you and you have Advantage on attack rolls against it",
                    ),
                    (
                        "Recharge",
                        "Once per Short or Long Rest, or expend a Pact Magic spell slot (no action required)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you form a telepathic bond with a creature using your Awakened Mind, you can force that creature to make a Wisdom saving throw against your spell save DC. On a failed save, the creature has Disadvantage on attack rolls against you, and you have Advantage on attack rolls against that creature for the duration of the bond.\n"
            "Once you use this feature, you can't use it again until you finish a Short or Long Rest unless you expend a Pact Magic spell slot (no action required) to restore your use of it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class EldritchHex(Feature):
    def __init__(self):
        super().__init__(
            name="Eldritch Hex",
            origin="Great Old One Patron Warlock Level 10",
            usage_tags=["control"],
        )

    def granted_spells(self) -> list[FeatureSpell]:
        return [FeatureSpell(Spells.Hex, ruling="Always prepared")]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Always prepared", "Hex"),
                    (
                        "Curse",
                        "When you cast Hex and choose an ability, the target also has Disadvantage on saving throws of that ability for the spell's duration",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your alien patron grants you a powerful curse. You always have the Hex spell prepared. When you cast Hex and choose an ability, the target also has Disadvantage on saving throws of the chosen ability for the duration of the spell."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class ThoughtShield(Feature):
    def __init__(self):
        super().__init__(
            name="Thought Shield",
            origin="Great Old One Patron Warlock Level 10",
            usage_tags=["buff", "damage"],
        )
        self._resistance = DamageResistance(DamageType.PSYCHIC)

    def apply(self, ledger_writer: LedgerWriter):
        self._resistance.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Shielded mind",
                        "Your thoughts can't be read by telepathy or other means unless you allow it",
                    ),
                    ("Resistance", "Psychic damage"),
                    (
                        "Retaliation",
                        "A creature that deals Psychic damage to you takes the same amount you take",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your thoughts can't be read by telepathy or other means unless you allow it. You also have Resistance to Psychic damage, and whenever a creature deals Psychic damage to you, that creature takes the same amount of damage that you take."
        return description


class CreateThrall(Feature):
    def __init__(self):
        super().__init__(
            name="Create Thrall",
            origin="Great Old One Patron Warlock Level 14",
            usage_tags=["heal", "damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Summon Aberration",
                        "When you cast it, you can make it need no Concentration: it then lasts 1 minute, and the Aberration arrives with Warlock level + Charisma modifier Temporary Hit Points",
                    ),
                    (
                        "Hex",
                        "The first time each turn the Aberration hits a creature under your Hex, it deals Hex's bonus damage as extra Psychic damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you cast Summon Aberration, you can modify it so that it doesn't require Concentration. If you do so, the spell's duration becomes 1 minute for that casting, and when summoned, the Aberration has a number of Temporary Hit Points equal to your Warlock level plus your Charisma modifier.\n"
            "In addition, the first time each turn the Aberration hits a creature under the effect of your Hex, the Aberration deals extra Psychic damage to the target equal to the bonus damage of that spell."
        )
        return description


@attr.dataclass
class WarlockGreatOldOneLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(GreatOldOneSpells())
        data.add_feature(AwakenedMind())
        data.add_feature(PsychicSpells())
        data.add_spell(Spells.DetectThoughts)
        data.add_spell(Spells.DissonantWhispers)
        data.add_spell(Spells.PhantasmalForce)
        data.add_spell(Spells.TashasHideousLaughter)


@attr.dataclass
class WarlockGreatOldOneLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Clairvoyance)
        data.add_spell(Spells.HungerOfHadar)


@attr.dataclass
class WarlockGreatOldOneLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ClairvoyantCombatant(),
            extends=AwakenedMind,
        )


@attr.dataclass
class WarlockGreatOldOneLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Confusion)
        data.add_spell(Spells.SummonAberration)


@attr.dataclass
class WarlockGreatOldOneLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ModifyMemory)
        data.add_spell(Spells.Telekinesis)


@attr.dataclass
class WarlockGreatOldOneLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(EldritchHex())
        data.add_feature(ThoughtShield())


@attr.dataclass
class WarlockGreatOldOneLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(CreateThrall())


class WarlockGreatOldOneCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass.THE_GREAT_OLD_ONE.value,
            skills=skills,
        )


class WarlockGreatOldOneMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass.THE_GREAT_OLD_ONE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WarlockSubclass.THE_GREAT_OLD_ONE,
    character_class=CharacterClass.WARLOCK,
    args_class=WarlockGreatOldOneCustomStarterClassArgs,
    levels={
        3: WarlockGreatOldOneLevel3,
        5: WarlockGreatOldOneLevel5,
        6: WarlockGreatOldOneLevel6,
        7: WarlockGreatOldOneLevel7,
        9: WarlockGreatOldOneLevel9,
        10: WarlockGreatOldOneLevel10,
        14: WarlockGreatOldOneLevel14,
    },
)
