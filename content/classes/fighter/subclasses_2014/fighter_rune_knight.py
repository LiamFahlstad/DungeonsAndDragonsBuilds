from rules.classes import CharacterClass
from rules.creatures import Language
from rules.abilities import Ability
from engine.features.feature import (
    FeatureUses,
    Feature,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDice,
    FeatureDuration,
    TimeUnit,
    FeatureTrigger,
)
from engine.features.improvements import GrantLanguage
from engine.ledger.ledger_writer import LedgerWriter
from rules.numbers import (
    MAX_PROFICIENCY_BONUS,
    levels_gained,
    proficiency_bonus,
    save_dc,
)
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.fighter.fighter import (
    FighterMulticlassBuilder,
    FighterCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import FighterSubclass2014
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick


class BonusProficiencies(Feature):
    def __init__(self):
        super().__init__(
            name="Bonus Proficiencies",
            origin="Rune Knight Fighter Level 3",
            trigger=FeatureTrigger.PASSIVE,
        )
        self._language = GrantLanguage(Language.GIANT)

    def apply(self, ledger_writer: LedgerWriter):
        self._language.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Tool proficiency", "Smith's Tools"),
                    ("Language", "Speak, read and write Giant"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You gain proficiency with smith's tools, and you learn to speak, read, and write Giant."
        return description


class RuneCarver(Feature):
    def __init__(self):
        super().__init__(
            name="Rune Carver",
            origin="Rune Knight Fighter Level 3",
            usage_tags=["damage", "buff", "control"],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        constitution_modifier = character.get_constitution_modifier()
        proficiency_bonus = character.get_proficiency_bonus()
        return save_dc(constitution_modifier, proficiency_bonus)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Inscribe magic runes onto your gear."),
            Facts(
                (
                    (
                        "Runes known",
                        "2; 3 at Fighter level 7; 4 at 10; 5 at 15. Swap one each time you gain a Fighter level.",
                    ),
                    (
                        "Inscribe",
                        "After a Long Rest, touch as many objects as runes you know (a weapon, armor, shield, jewelry or another worn or held item) and put a different rune on each. It lasts until your next Long Rest.",
                    ),
                    (
                        "Invoke",
                        "Each rune once per Short or Long Rest (twice from Fighter level 15, Master of Runes)",
                    ),
                    ("Save DC", dc_formula(Ability.CONSTITUTION)),
                )
            ),
            Option(
                "Runes",
                (
                    Table(
                        ("Rune", "While carried", "Invoke"),
                        (
                            (
                                "Cloud",
                                "Advantage on Dexterity (Sleight of Hand) and Charisma (Deception) checks",
                                "Reaction when you or a creature you can see within 30 feet is hit by an attack roll: the attack targets another creature within 30 feet (not the attacker), using the same roll, regardless of the attack's range",
                            ),
                            (
                                "Fire",
                                "Proficiency Bonus doubled on ability checks using a tool you're proficient with",
                                "When you hit with a weapon: +2d6 Fire damage; Strength save or Restrained for 1 minute, taking 2d6 Fire at the start of each of its turns (repeats the save each turn)",
                            ),
                            (
                                "Frost",
                                "Advantage on Wisdom (Animal Handling) and Charisma (Intimidation) checks",
                                "Bonus Action: +2 to Strength and Constitution checks and saves for 10 minutes",
                            ),
                            (
                                "Stone",
                                "Advantage on Wisdom (Insight) checks; Darkvision 120 feet",
                                "Reaction when a creature you can see ends its turn within 30 feet: Wisdom save or Charmed for 1 minute (Speed 0, Incapacitated; repeats the save each turn)",
                            ),
                            (
                                "Hill (Fighter 7+)",
                                "Advantage on saves against being Poisoned; Resistance to Poison damage",
                                "Bonus Action: Resistance to Bludgeoning, Piercing and Slashing damage for 1 minute",
                            ),
                            (
                                "Storm (Fighter 7+)",
                                "Advantage on Intelligence (Arcana) checks; you can't be surprised unless Incapacitated",
                                "Bonus Action: for 1 minute or until you're Incapacitated, use your Reaction to give Advantage or Disadvantage to an attack roll, save or check by you or a creature you can see within 60 feet",
                            ),
                        ),
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can use magic runes to enhance your gear. You learn two runes of your choice, from among the runes described below, and each time you gain a level in this class, you can replace one rune you know with a different one from this feature. When you reach certain levels in this class, you learn additional runes, as shown in the Runes Known table.\n"
            "\n"
            "Runes Known\n"
            "Fighter Level\tNumber of Runes\n"
            "3rd\t2\n"
            "7th\t3\n"
            "10th\t4\n"
            "15th\t5\n"
            "\n"
            "Whenever you finish a long rest, you can touch a number of objects equal to the number of runes you know, and you inscribe a different rune onto each of the objects. To be eligible, an object must be a weapon, a suit of armor, a shield, a piece of jewelry, or something else you can wear or hold in a hand. Your rune remains on an object until you finish a long rest, and an object can bear only one of your runes at a time.\n"
            "\n"
            "The following runes are available to you when you learn a rune. If a rune has a level requirement, you must be at least that level in this class to learn the rune. If a rune requires a saving throw, your Rune Magic save DC equals 8 + your proficiency bonus + your Constitution modifier.\n"
            "\n"
            "Cloud Rune. This rune emulates the deceptive magic used by some cloud giants. While wearing or carrying an object inscribed with this rune, you have advantage on Dexterity (Sleight of Hand) checks and Charisma (Deception) checks.\n"
            "    In addition, when you or a creature you can see within 30 feet of you is hit by an attack roll, you can use your reaction to invoke the rune and choose a different creature within 30 feet of you, other than the attacker. The chosen creature becomes the target of the attack, using the same roll. This magic can transfer the attack's effects regardless of the attack's range. Once you invoke this rune, you can't do so again until you finish a short or long rest.\n"
            "\n"
            "Fire Rune. This rune's magic channels the masterful craftsmanship of great smiths. While wearing or carrying an object inscribed with this rune, your proficiency bonus is doubled for any ability check you make that uses your proficiency with a tool.\n"
            "    In addition, when you hit a creature with an attack using a weapon, you can invoke the rune to summon fiery shackles: the target takes an extra 2d6 fire damage, and it must succeed on a Strength saving throw or be restrained for 1 minute. While restrained by the shackles, the target takes 2d6 fire damage at the start of each of its turns. The target can repeat the saving throw at the end of each of its turns, banishing the shackles on a success. Once you invoke this rune, you can't do so again until you finish a short or long rest.\n"
            "\n"
            "Frost Rune. This rune's magic evokes the might of those who survive in the wintry wilderness, such as frost giants. While wearing or carrying an object inscribed with this rune, you have advantage on Wisdom (Animal Handling) checks and Charisma (Intimidation) checks.\n"
            "    In addition, you can invoke the rune as a bonus action to increase your sturdiness. For 10 minutes, you gain a +2 bonus to all ability checks and saving throws that use Strength or Constitution. Once you invoke this rune, you can't do so again until you finish a short or long rest.\n"
            "\n"
            "Stone Rune. This rune's magic channels the judiciousness associated with stone giants. While wearing or carrying an object inscribed with this rune, you have advantage on Wisdom (Insight) checks, and you have darkvision out to a range of 120 feet.\n"
            "    In addition, when a creature you can see ends its turn within 30 feet of you, you can use your reaction to invoke the rune and force the creature to make a Wisdom saving throw. Unless the save succeeds, the creature is charmed by you for 1 minute. While charmed in this way, the creature has a speed of 0 and is incapacitated, descending into a dreamy stupor. The creature repeats the saving throw at the end of each of its turns, ending the effect on a success. Once you invoke this rune, you can't do so again until you finish a short or long rest.\n"
            "\n"
            "Hill Rune (7th Level or Higher). This rune's magic bestows a resilience reminiscent of a hill giant. While wearing or carrying an object that bears this rune, you have advantage on saving throws against being poisoned, and you have resistance against poison damage.\n"
            "    In addition, you can invoke the rune as a bonus action, gaining resistance to bludgeoning, piercing, and slashing damage for 1 minute. Once you invoke this rune, you can't do so again until you finish a short or long rest.\n"
            "\n"
            "Storm Rune (7th Level or Higher). Using this rune, you can glimpse the future like a storm giant seer. While wearing or carrying an object inscribed with this rune, you have advantage on Intelligence (Arcana) checks, and you can't be surprised as long as you aren't incapacitated.\n"
            "    In addition, you can invoke the rune as a bonus action to enter a prophetic state for 1 minute or until you're incapacitated. Until the state ends, when you or another creature you can see within 60 feet of you makes an attack roll, a saving throw, or an ability check, you can use your reaction to cause the roll to have advantage or disadvantage. Once you invoke this rune, you can't do so again until you finish a short or long rest.\n"
            + self._current_values(character)
        )
        return description

    @staticmethod
    def _current_values(character: CharacterView) -> str:
        fighter_level = character.get_class_level(CharacterClass.FIGHTER)
        runes_known = (
            5
            if fighter_level >= 15
            else 4 if fighter_level >= 10 else 3 if fighter_level >= 7 else 2
        )
        invocations = "twice" if character.has_feature(MasterOfRunes) else "once"
        return f"Runes known right now: {runes_known}, each invoked {invocations} per short or long rest."


GIANTS_MIGHT_DICE = FeatureDice(
    "Extra Damage",
    (
        (3, "1d6"),
        (10, "1d8"),
        (18, "1d10"),
    ),
    CharacterClass.FIGHTER,
)


class GiantsMight(Feature):
    def __init__(self):
        super().__init__(
            name="Giant's Might",
            origin="Rune Knight Fighter Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(1, TimeUnit.MINUTE),
            ),
            usage_tags=["buff", "damage"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=levels_gained(proficiency_bonus, from_level=3),
            ),
            dice=GIANTS_MIGHT_DICE,
        )

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses and the extra damage die are in the panel below.
        return [
            Paragraph("Imbue yourself with the might of giants."),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Duration", "1 minute"),
                    (
                        "Size",
                        "If smaller than Large, you become Large with what you're wearing (if there's room)",
                    ),
                    ("Strength", "Advantage on Strength checks and saving throws"),
                    (
                        "Damage",
                        "Once on each of your turns, one weapon or unarmed strike hit deals extra damage equal to your Extra Damage die (see Dice below)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You have learned how to imbue yourself with the might of giants. As a bonus action, you magically gain the following benefits, which last for 1 minute:\n"
            "    * If you are smaller than Large, you become Large, along with anything you are wearing. If you lack the room to become Large, your size doesn't change.\n"
            "    * You have advantage on Strength checks and Strength saving throws.\n"
            "    * Once on each of your turns, one of your attacks with a weapon or an unarmed strike can deal an extra 1d6 damage to a target on a hit.\n"
            "\n"
            "You can use this feature a number of times equal to your proficiency bonus, and you regain all expended uses of it when you finish a long rest.\n"
            f"Your extra damage right now: {self._damage_die(character)}."
        )
        return description

    @staticmethod
    def _damage_die(character: CharacterView) -> str:
        """1d6, 1d8 with Great Stature, 1d10 with Runic Juggernaut."""
        if character.has_feature(RunicJuggernaut):
            return "1d10"
        if character.has_feature(GreatStature):
            return "1d8"
        return "1d6"

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class RunicShield(Feature):
    def __init__(self):
        super().__init__(
            name="Runic Shield",
            origin="Rune Knight Fighter Level 7",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="60 Feet"
            ),
            usage_tags=["buff"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=levels_gained(proficiency_bonus, from_level=7),
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Proficiency Bonus per Long Rest) are in the panel below.
        return [
            Paragraph("Invoke your rune magic to protect your allies."),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "Another creature you can see within 60 feet is hit by an attack roll",
                    ),
                    (
                        "Effect",
                        "The attacker rerolls the d20 and must use the new roll",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You learn to invoke your rune magic to protect your allies. When another creature you can see within 60 feet of you is hit by an attack roll, you can use your reaction to force the attacker to reroll the d20 and use the new roll.\n"
            "\n"
            "You can use this feature a number of times equal to your proficiency bonus, and you regain all expended uses when you finish a long rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()


class GreatStature(Feature):
    def __init__(self):
        super().__init__(
            name="Great Stature",
            origin="Rune Knight Fighter Level 10",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("The magic of your runes permanently alters you."),
            Facts(
                (
                    (
                        "Height",
                        "When you gain this feature, roll 3d4 and grow that many inches",
                    ),
                    ("Giant's Might extra damage", "1d8"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The magic of your runes permanently alters you. When you gain this feature, roll 3d4. You grow a number of inches in height equal to the roll (determine the exact result as you wish).\n"
            "\n"
            "Moreover, the extra damage you deal with your Giant's Might feature increases to 1d8."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class MasterOfRunes(Feature):
    def __init__(self):
        super().__init__(
            name="Master of Runes",
            origin="Rune Knight Fighter Level 15",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Rune Carver", "Invoke each rune you know twice instead of once"),
                    ("Recharge", "Regain all expended uses on a Short or Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You can invoke each rune you know from your Rune Carver feature twice, rather than once, and you regain all expended uses when you finish a short or long rest."
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST


class RunicJuggernaut(Feature):
    def __init__(self):
        super().__init__(
            name="Runic Juggernaut",
            origin="Rune Knight Fighter Level 18",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Amplify your rune-powered transformation."),
            Facts(
                (
                    ("Giant's Might extra damage", "1d10"),
                    ("Size", "Giant's Might can make you Huge"),
                    ("Reach", "+5 feet while you're Huge"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You learn how to amplify your rune-powered transformation. As a result, the extra damage you deal with the Giant's Might feature increases to 1d10. Moreover, when you use that feature, your size can increase to Huge, and while you are that size, your reach increases by 5 feet."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class FighterRuneKnightLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(BonusProficiencies())
        data.add_feature(RuneCarver())
        data.add_feature(GiantsMight())


@attr.dataclass
class FighterRuneKnightLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RunicShield())


@attr.dataclass
class FighterRuneKnightLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            GreatStature(),
            extends=GiantsMight,
        )


@attr.dataclass
class FighterRuneKnightLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            MasterOfRunes(),
            extends=RuneCarver,
        )


@attr.dataclass
class FighterRuneKnightLevel18(class_builder.SubclassLevel18):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RunicJuggernaut(),
            extends=GiantsMight,
        )


class FighterRuneKnightCustomStarterClassArgs(FighterCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=FighterSubclass2014.RUNE_KNIGHT.value,
            skills=skills,
        )


class FighterRuneKnightMulticlassBuilder(FighterMulticlassBuilder):

    def __init__(
        self,
        fighter_level_features: class_builder.BaseClassLevelFeatures,
        fighter_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            fighter_level_features=fighter_level_features,
            fighter_level=fighter_level,
            subclass=FighterSubclass2014.RUNE_KNIGHT.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=FighterSubclass2014.RUNE_KNIGHT,
    character_class=CharacterClass.FIGHTER,
    args_class=FighterRuneKnightCustomStarterClassArgs,
    levels={
        3: FighterRuneKnightLevel3,
        7: FighterRuneKnightLevel7,
        10: FighterRuneKnightLevel10,
        15: FighterRuneKnightLevel15,
        18: FighterRuneKnightLevel18,
    },
)
