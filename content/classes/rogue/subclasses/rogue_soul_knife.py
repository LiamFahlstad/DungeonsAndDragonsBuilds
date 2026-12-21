from rules.classes import CharacterClass
from rules.abilities import Ability
from rules.dice import Dice
from rules.numbers import PSIONIC_ENERGY_DICE_GAINED_AT, psionic_energy_dice, save_dc
from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDice,
    FeatureDuration,
    TimeUnit,
)
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, dc_formula
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.rogue.rogue import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass
from rules.abilities import Skill
from engine.spells.spell_list import SpellPick

PSIONIC_ENERGY_DIE = FeatureDice.from_function(
    "Psionic Energy Die",
    lambda level: Dice(1, psionic_energy_dice(level)[0]),
    from_level=3,
    scales_with=CharacterClass.ROGUE,
)


class PsionicPower(Feature):
    def __init__(self):
        super().__init__(
            name="Psionic Power",
            origin="Soulknife Rogue Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration="Hours Based on Energy Die Roll",
                range="1 Mile",
            ),
            usage_tags=["utility"],
            uses=FeatureUses(
                max_uses=len(PSIONIC_ENERGY_DICE_GAINED_AT),
                regain_all=RegainedOn.LONG_REST,
                regain_some=(1, RegainedOn.SHORT_REST),
                gained_at=PSIONIC_ENERGY_DICE_GAINED_AT,
            ),
            dice=PSIONIC_ENERGY_DIE,
        )

    def number_of_uses(self, character: CharacterView) -> int:
        return psionic_energy_dice(character.get_class_level(CharacterClass.ROGUE))[1]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Dice count, size and recharge are in the panel below.
        return [
            Paragraph("Psionic Energy Dice fuel this subclass's powers."),
            Facts(
                (
                    (
                        "Dice",
                        "Only this subclass's features use these dice. You can't use a power that needs a die when all your dice are expended.",
                    ),
                )
            ),
            Option(
                "Psi-Bolstered Knack",
                (
                    Facts(
                        (
                            (
                                "Trigger",
                                "You fail an ability check using a skill or tool you're proficient with",
                            ),
                            (
                                "Effect",
                                "Roll a Psionic Energy Die and add it to the check. The die is expended only if the check then succeeds.",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Psychic Whispers",
                (
                    Facts(
                        (
                            ("Action", "Magic action"),
                            (
                                "Targets",
                                "Up to your Proficiency Bonus in creatures you can see",
                            ),
                            (
                                "Duration",
                                "Hours equal to one roll of a Psionic Energy Die",
                            ),
                            (
                                "Effect",
                                "You and they can speak telepathically (no action required) while within 1 mile of each other. Any of them can end its connection at any time (no action required).",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You harbor a wellspring of psionic energy within yourself. It is represented by your Psionic Energy Dice, which fuel certain powers you have from this subclass. The Soulknife Energy Dice table shows the number of these dice you have when you reach certain Rogue levels, and the table shows the die size.\n"
            "Soulknife Energy Dice\n"
            "Rogue Level	Die Size	Number\n"
            "3	D6	4\n"
            "5	D8	6\n"
            "9	D8	8\n"
            "11	D10	8\n"
            "13	D10	10\n"
            "17	D12	12\n"
            "Any features in this subclass that use a Psionic Energy Die use only the dice from this subclass. Some of your powers expend a Psionic Energy Die, as specified in the power's description, and you can't use the power if it requires you to use a die when your Psionic Energy Dice are all expended.\n"
            "You regain one of your expended Psionic Energy Dice when you finish a Short Rest, and you regain all of them when you finish a Long Rest.\n"
            "Psi-Bolstered Knack. If you fail an ability check using a skill or tool with which you have proficiency, you can roll one Psionic Energy Die and add the number rolled to the check, potentially turning failure into success. The die is expended only if the roll then succeeds.\n"
            "Psychic Whispers. You can establish telepathic communication between yourself and others. As a Magic action, choose one or more creatures you can see, up to a number of creatures equal to your Proficiency Bonus, and then roll one Psionic Energy Die. For a number of hours equal to the number rolled, the chosen creatures can speak telepathically to you, and you can speak telepathically with them. To send or receive a message (no action required), you and the other creature must be within 1 mile of each other. A creature can end the telepathic connection at any time (no action required).\n"
            + self._current_values(character)
        )
        return description

    @staticmethod
    def _current_values(character: CharacterView) -> str:
        die, count = psionic_energy_dice(
            character.get_class_level(CharacterClass.ROGUE)
        )
        return (
            f"Your Psionic Energy Dice right now: {count} {die.notation}s. "
            f"Psychic Whispers links up to {character.get_proficiency_bonus()} creatures."
        )

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_OR_LONG_REST


class PsychicBlades(Feature):
    def __init__(self):
        super().__init__(
            name="Psychic Blades",
            origin="Soulknife Rogue Level 3",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Manifest a blade of psychic energy in your free hand when you take the Attack action or make an Opportunity Attack."
            ),
            Facts(
                (
                    ("Weapon", "Simple Melee; Finesse, Thrown (range 60/120 feet)"),
                    (
                        "Damage",
                        "1d6 Psychic + the ability modifier used for the attack roll",
                    ),
                    (
                        "Mastery",
                        "Vex (free; doesn't count against your Weapon Mastery choices)",
                    ),
                    ("After the attack", "The blade vanishes, leaving no mark"),
                    (
                        "Second blade",
                        "After attacking with a blade on your turn, a Bonus Action attack with a second blade if your other hand is free; its damage die is 1d4",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can manifest shimmering blades of psychic energy. Whenever you take the Attack action or make an Opportunity Attack, you can manifest a Psychic Blade in your free hand and make the attack with that blade. The magic blade has the following traits:\n"
            "Weapon Category: Simple Melee\n"
            "Damage on a Hit: 1d6 Psychic plus the ability modifier used for the attack roll\n"
            "Properties: Finesse, Thrown (range 60/120 feet)\n"
            "Mastery: Vex (you can use this property, and it doesn't count against the number of properties you can use with Weapon Mastery)\n"
            "The blade vanishes immediately after it hits or misses its target, and it leaves no mark if it deals damage.\n"
            "After you attack with the blade on your turn, you can make a melee or ranged attack with a second psychic blade as a Bonus Action on the same turn if your other hand is free to create it. The damage die of this bonus attack is 1d4 instead of 1d6."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class SoulBlades(Feature):
    def __init__(self):
        super().__init__(
            name="Soul Blades",
            origin="Soulknife Rogue Level 9",
            activation=FeatureActivation(range="Up to 120 Feet"),
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("New powers for your Psychic Blades."),
            Option(
                "Homing Strikes",
                (
                    Facts(
                        (
                            ("Trigger", "You miss with a Psychic Blade attack roll"),
                            (
                                "Effect",
                                "Roll a Psionic Energy Die and add it to the roll. The die is expended only if the attack then hits.",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Psychic Teleportation",
                (
                    Facts(
                        (
                            ("Action", "Bonus Action"),
                            ("Cost", "One Psionic Energy Die; roll it"),
                            (
                                "Effect",
                                "Throw a Psychic Blade at an unoccupied space you can see up to 10 x the roll feet away, then teleport there; the blade vanishes",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can now use the following powers with your Psychic Blades.\n"
            "Homing Strikes. If you make an attack roll with your Psychic Blade and miss the target, you can roll one Psionic Energy Die and add the number rolled to the attack roll. If this causes the attack to hit, the die is expended.\n"
            "Psychic Teleportation. As a Bonus Action, you manifest a Psychic Blade, expend one Psionic Energy Die and roll it, and throw the blade at an unoccupied space you can see up to a number of feet away equal to 10 times the number rolled. You then teleport to that space, and the blade vanishes."
        )
        return description


class PsychicVeil(Feature):
    def __init__(self):
        super().__init__(
            name="Psychic Veil",
            origin="Soulknife Rogue Level 13",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR, or_until="Until Dismissed"),
            ),
            usage_tags=["buff"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Weave a veil of psychic static to mask yourself."),
            Facts(
                (
                    ("Action", "Magic action"),
                    ("Effect", "You have the Invisible condition"),
                    (
                        "Duration",
                        "1 hour, or until you dismiss it (no action required)",
                    ),
                    (
                        "Ends early",
                        "Immediately after you deal damage to a creature or force one to make a saving throw",
                    ),
                    (
                        "Restore",
                        "Expend a Psionic Energy Die (no action required) to regain the use",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can weave a veil of psychic static to mask yourself. As a Magic action, you gain the Invisible condition for 1 hour or until you dismiss the effect (no action required). This invisibility ends early immediately after you deal damage to a creature or you force a creature to make a saving throw.\n"
            "Once you use this feature, you can't do so again until you finish a Long Rest unless you expend a Psionic Energy Die (no action required) to restore your use of it."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class RendMind(Feature):
    def __init__(self):
        super().__init__(
            name="Rend Mind",
            origin="Soulknife Rogue Level 17",
            activation=FeatureActivation(duration=FeatureDuration(1, TimeUnit.MINUTE)),
            usage_tags=["control"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.LONG_REST),
        )

    def calculate_dc(self, character: CharacterView) -> int:
        dexterity_modifier = character.get_dexterity_modifier()
        proficiency_bonus = character.get_proficiency_bonus()
        return save_dc(dexterity_modifier, proficiency_bonus)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-Long-Rest box is in the panel below.
        return [
            Paragraph("Sweep your Psychic Blades through a creature's mind."),
            Facts(
                (
                    (
                        "Trigger",
                        "You deal Sneak Attack damage to a creature with your Psychic Blades",
                    ),
                    ("Save", f"Wisdom, DC {dc_formula(Ability.DEXTERITY)}"),
                    (
                        "Failed",
                        "Stunned for 1 minute; it repeats the save at the end of each of its turns, ending the effect on a success",
                    ),
                    (
                        "Recharge",
                        "Once per Long Rest, or expend three Psionic Energy Dice (no action required) to restore it",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You can sweep your Psychic Blades through a creature's mind. When you use you Psychic Blades to deal Sneak Attack damage to a creature, you can force that target to make a Wisdom saving throw (DC 8 plus your Dexterity modifier and Proficiency Bonus). If the save fails, the target has the Stunned condition for 1 minute. The Stunned target repeats the save at the end of each of its turns, ending the effect on itself with a success.\n"
            "Once you use this feature, you can't do so again until you finish a Long Rest unless you expend three Psionic Energy Dice (no action required) to restore your use of it."
        )
        return description


@attr.dataclass
class RogueSoulKnifeLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PsionicPower())
        data.add_feature(PsychicBlades())


@attr.dataclass
class RogueSoulKnifeLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SoulBlades(),
            extends=PsychicBlades,
        )


@attr.dataclass
class RogueSoulKnifeLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(PsychicVeil())


@attr.dataclass
class RogueSoulKnifeLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            RendMind(),
            extends=PsychicBlades,
        )


class RogueSoulKnifeCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.SOUL_KNIFE.value,
            skills=skills,
        )


class RogueSoulKnifeMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.SOUL_KNIFE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RogueSubclass.SOUL_KNIFE,
    character_class=CharacterClass.ROGUE,
    args_class=RogueSoulKnifeCustomStarterClassArgs,
    levels={
        3: RogueSoulKnifeLevel3,
        9: RogueSoulKnifeLevel9,
        13: RogueSoulKnifeLevel13,
        17: RogueSoulKnifeLevel17,
    },
)
