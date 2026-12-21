from rules.classes import WarlockGenieKind, CharacterClass
from rules.damage import DamageType
from engine.features.feature import (
    RegainedOn,
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from engine.features.improvements import DamageResistance
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import MAX_PROFICIENCY_BONUS, levels_gained, proficiency_bonus
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, Table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.warlock.warlock import (
    WarlockMulticlassBuilder,
    WarlockCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import WarlockSubclass2014, WarlockGenieKind
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick

_WRATH_DAMAGE_TYPE = {
    WarlockGenieKind.DAO: "bludgeoning",
    WarlockGenieKind.DJINNI: "thunder",
    WarlockGenieKind.EFREETI: "fire",
    WarlockGenieKind.MARID: "cold",
}
_ELEMENTAL_GIFT_RESISTANCE = {
    WarlockGenieKind.DAO: DamageType.BLUDGEONING,
    WarlockGenieKind.DJINNI: DamageType.THUNDER,
    WarlockGenieKind.EFREETI: DamageType.FIRE,
    WarlockGenieKind.MARID: DamageType.COLD,
}


class GenieExpandedSpells(Feature):
    def __init__(self, kind: WarlockGenieKind):
        super().__init__(
            name="Expanded Spell List", origin="The Genie Patron Warlock Level 3"
        )
        self.kind = kind

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        kind_spells = {
            WarlockGenieKind.DAO: (
                "Sanctuary",
                "Spike Growth",
                "Meld into Stone",
                "Stone Shape",
                "Wall of Stone",
            ),
            WarlockGenieKind.DJINNI: (
                "Thunderwave",
                "Gust of Wind",
                "Wind Wall",
                "Greater Invisibility",
                "Seeming",
            ),
            WarlockGenieKind.EFREETI: (
                "Burning Hands",
                "Scorching Ray",
                "Fireball",
                "Fire Shield",
                "Flame Strike",
            ),
            WarlockGenieKind.MARID: (
                "Fog Cloud",
                "Blur",
                "Sleet Storm",
                "Control Water",
                "Cone of Cold",
            ),
        }[self.kind]
        genie_spells = (
            "Detect Evil and Good",
            "Phantasmal Force",
            "Create Food and Water",
            "Phantasmal Killer",
            "Creation",
        )
        return [
            Paragraph(
                f"The Genie spells and your patron's {self.kind.value} spells are added to the Warlock spell list for you."
            ),
            Table(
                ("Spell level", "Genie", self.kind.value),
                tuple(
                    (str(level), genie, kind)
                    for level, genie, kind in zip(
                        range(1, 6), genie_spells, kind_spells
                    )
                )
                + (("9", "Wish", "-"),),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The Genie lets you choose from an expanded list of spells when you learn a Warlock spell. The Genie Expanded Spells table shows the genie spells that are added to the Warlock spell list for you, along with the spells associated in the table with your patron's kind: Dao, Djinni, Efreeti, or Marid.\n"
            "Genie Expanded Spells\n"
            "Spell Level\tGenie Spells\tDao Spells\tDjinni Spells\tEfreeti Spells\tMarid Spells\n"
            "1st\tDetect Evil and Good\tSanctuary\tThunderwave\tBurning Hands\tFog Cloud\n"
            "2nd\tPhantasmal Force\tSpike Growth\tGust of Wind\tScorching Ray\tBlur\n"
            "3rd\tCreate Food and Water\tMeld into Stone\tWind Wall\tFireball\tSleet Storm\n"
            "4th\tPhantasmal Killer\tStone Shape\tGreater Invisibility\tFire Shield\tControl Water\n"
            "5th\tCreation\tWall of Stone\tSeeming\tFlame Strike\tCone of Cold\n"
            "9th\tWish\t—\t—\t—\t—\n"
            f"You have chosen the {self.kind.value} kind, so the Genie spells and the {self.kind.value} spells are always added to your Warlock spell list."
        )
        return description


class GeniesVessel(Feature):
    def __init__(self, kind: WarlockGenieKind):
        super().__init__(
            name="Genie's Vessel",
            origin="The Genie Patron Warlock Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration="Until Leaving Vessel or Long Rest",
            ),
            usage_tags=["damage"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )
        self.kind = kind

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box for Bottled Respite is in the panel below.
        return [
            Paragraph(
                "Your patron's gift: a Tiny vessel you can use as a spellcasting focus for your Warlock spells. Its powers work while you touch it."
            ),
            Facts(
                (
                    (
                        "Vessel",
                        "AC = your spell save DC. Hit Points = Warlock level + Proficiency Bonus. Immune to Poison and Psychic damage.",
                    ),
                    (
                        "Replace it",
                        "If it's destroyed or lost, a 1-hour ceremony during a Short or Long Rest gets a new one (the old one is destroyed). It vanishes when you die.",
                    ),
                )
            ),
            Option(
                "Bottled Respite",
                (
                    Facts(
                        (
                            ("Action", "Action"),
                            (
                                "Effect",
                                "Vanish into the vessel: a comfortable 20-foot-radius, 20-foot-high cylinder. You can hear the area around the vessel.",
                            ),
                            ("Duration", "Up to 2 x Proficiency Bonus hours"),
                            (
                                "Leaving",
                                "Bonus Action, or early if you die or the vessel is destroyed; you appear in the nearest unoccupied space. Objects left inside stay until carried out; if the vessel is destroyed, they appear in the nearest unoccupied spaces.",
                            ),
                            ("Limit", "Once per Long Rest"),
                        )
                    ),
                ),
            ),
            Option(
                "Genie's Wrath",
                (
                    Facts(
                        (
                            (
                                "Trigger",
                                "Once during each of your turns, when you hit with an attack roll",
                            ),
                            (
                                "Damage",
                                f"+ Proficiency Bonus {_WRATH_DAMAGE_TYPE[self.kind].capitalize()} damage ({self.kind.value})",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        damage_type = _WRATH_DAMAGE_TYPE[self.kind]
        description = (
            "Also at 1st level, your patron gifts you a magical vessel that grants you a measure of the genie's power. The vessel is a Tiny object, and you can use it as a spellcasting focus for your Warlock spells. You decide what the object is (an oil lamp, an urn, a ring with a compartment, a stoppered bottle, a hollow statuette, an ornate lantern, or another vessel of your choice).\n"
            "\n"
            "While you are touching the vessel, you can use it in the following ways:\n"
            "\n"
            "Bottled Respite. As an action, you can magically vanish and enter your vessel, which remains in the space you left. The interior of the vessel is an extradimensional space in the shape of a 20-foot-radius cylinder, 20 feet high, and resembles your vessel. The interior is appointed with cushions and low tables and is a comfortable temperature. While inside, you can hear the area around your vessel as if you were in its space. You can remain inside the vessel up to a number of hours equal to twice your proficiency bonus. You exit the vessel early if you use a bonus action to leave, if you die, or if the vessel is destroyed. When you exit the vessel, you appear in the unoccupied space closest to it. Any objects left in the vessel remain there until carried out, and if the vessel is destroyed, every object stored there harmlessly appears in the unoccupied spaces closest to the vessel's former space. Once you enter the vessel, you can't enter again until you finish a long rest.\n"
            "\n"
            "Genie's Wrath. Once during each of your turns when you hit with an attack roll, you can deal extra damage to the target equal to your proficiency bonus. The type of this damage is determined by your patron: bludgeoning (Dao), thunder (Djinni), fire (Efreeti), or cold (Marid).\n"
            "\n"
            "The vessel's AC equals your spell save DC. Its hit points equal your Warlock level plus your proficiency bonus, and it is immune to poison and psychic damage.\n"
            "\n"
            "If the vessel is destroyed or you lose it, you can perform a 1-hour ceremony to receive a replacement from your patron. This ceremony can be performed during a short or long rest, and the previous vessel is destroyed if it still exists. The vessel vanishes in a flare of elemental power when you die.\n"
            "\n"
            f"You have chosen the {self.kind.value} kind, so your Genie's Wrath deals {damage_type} damage."
        )
        return description


class ElementalGift(Feature):
    def __init__(self, kind: WarlockGenieKind):
        super().__init__(
            name="Elemental Gift",
            origin="The Genie Patron Warlock Level 6",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE),
            ),
            usage_tags=["buff", "utility"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=levels_gained(proficiency_bonus, from_level=6),
            ),
        )
        self.kind = kind

    def apply(self, ledger_writer: LedgerWriter):
        # "You now have resistance to a damage type determined by your
        # patron's kind" (the flight is the activated part).
        DamageResistance(_ELEMENTAL_GIFT_RESISTANCE[self.kind]).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Facts(
                (
                    (
                        "Resistance",
                        f"{_ELEMENTAL_GIFT_RESISTANCE[self.kind].value} damage ({self.kind.value}); Dao bludgeoning, Djinni thunder, Efreeti fire, Marid cold",
                    ),
                    (
                        "Flight",
                        "Bonus Action: flying speed of 30 feet with hover for 10 minutes. Proficiency Bonus times per long rest.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        damage_type = _WRATH_DAMAGE_TYPE[self.kind]
        description = (
            "At 6th level, you begin to take on characteristics of your patron's kind. You now have resistance to a damage type determined by your patron's kind: bludgeoning (Dao), thunder (Djinni), fire (Efreeti), or cold (Marid).\n"
            "\n"
            "In addition, as a bonus action, you can give yourself a flying speed of 30 feet that lasts for 10 minutes, during which you can hover. You can use this bonus action a number of times equal to your proficiency bonus, and you regain all expended uses when you finish a long rest.\n"
            "\n"
            f"You have chosen the {self.kind.value} kind, so you have resistance to {damage_type} damage."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class SanctuaryVessel(Feature):
    def __init__(self):
        super().__init__(
            name="Sanctuary Vessel",
            origin="The Genie Patron Warlock Level 10",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION, range="30 Feet"
            ),
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your Genie's Vessel becomes a shared sanctuary."),
            Facts(
                (
                    (
                        "Guests",
                        "When you enter it with Bottled Respite, bring up to five willing creatures you can see within 30 feet",
                    ),
                    (
                        "Eject",
                        "Bonus Action: eject any number of them. Everyone is ejected if you leave or die or the vessel is destroyed.",
                    ),
                    (
                        "Rest",
                        "Anyone inside for 10 minutes gains the benefit of a short rest, and adds your Proficiency Bonus to hit points regained from Hit Dice spent there",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "At 10th level, when you enter your Genie's Vessel via the Bottled Respite feature, you can now choose up to five willing creatures that you can see within 30 feet of you, and the chosen creatures are drawn into the vessel with you.\n"
            "\n"
            "As a bonus action, you can eject any number of creatures from the vessel, and everyone is ejected if you leave or die or if the vessel is destroyed.\n"
            "\n"
            "In addition, anyone (including you) who remains within the vessel for at least 10 minutes gains the benefit of finishing a short rest, and anyone can add your proficiency bonus to the number of hit points they regain if they spend any Hit Dice as part of a short rest there."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class LimitedWish(Feature):
    def __init__(self):
        super().__init__(
            name="Limited Wish",
            origin="The Genie Patron Warlock Level 14",
            activation=FeatureActivation(action_type=ActionType.ACTION),
            usage_tags=["utility"],
            uses=FeatureUses(
                max_uses=1,
                regain_all=RegainedOn.LONG_REST,
                cadence_label="1d4 long rests",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Action", "Action: speak your desire to your Genie's Vessel"),
                    (
                        "Effect",
                        "The effect of one spell of 6th level or lower with a casting time of 1 action, from any class's list, with no requirements or costly components",
                    ),
                    ("Recharge", "After you finish 1d4 long rests"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "At 14th level, you entreat your patron to grant you a small wish. As an action, you can speak your desire to your Genie's Vessel, requesting the effect of one spell that is 6th level or lower and has a casting time of 1 action. The spell can be from any class's spell list, and you don't need to meet the requirements in that spell, including costly components: the spell simply takes effect as part of this action.\n"
            "\n"
            "Once you use this feature, you can't use it again until you finish 1d4 long rests."
        )
        return description


@attr.dataclass
class WarlockTheGenieLevel3(class_builder.SubclassLevel3):
    genie_kind: WarlockGenieKind

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(GenieExpandedSpells(kind=self.genie_kind))
        data.add_feature(GeniesVessel(kind=self.genie_kind))


@attr.dataclass
class WarlockTheGenieLevel6(class_builder.SubclassLevel6):
    genie_kind: WarlockGenieKind

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ElementalGift(kind=self.genie_kind))


@attr.dataclass
class WarlockTheGenieLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SanctuaryVessel(),
            extends=GeniesVessel,
        )


@attr.dataclass
class WarlockTheGenieLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            LimitedWish(),
            extends=GeniesVessel,
        )


class WarlockTheGenieCustomStarterClassArgs(WarlockCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=WarlockSubclass2014.THE_GENIE.value,
            skills=skills,
        )


class WarlockTheGenieMulticlassBuilder(WarlockMulticlassBuilder):

    def __init__(
        self,
        warlock_level_features: class_builder.BaseClassLevelFeatures,
        warlock_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            warlock_level_features=warlock_level_features,
            warlock_level=warlock_level,
            subclass=WarlockSubclass2014.THE_GENIE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=WarlockSubclass2014.THE_GENIE,
    character_class=CharacterClass.WARLOCK,
    args_class=WarlockTheGenieCustomStarterClassArgs,
    levels={
        3: WarlockTheGenieLevel3,
        6: WarlockTheGenieLevel6,
        10: WarlockTheGenieLevel10,
        14: WarlockTheGenieLevel14,
    },
)
