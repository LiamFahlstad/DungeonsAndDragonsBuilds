from rules.classes import BarbarianStormEnvironment, CharacterClass
from rules.damage import DamageType
from rules.abilities import Ability
from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDice,
)
from engine.features.improvements import DamageResistance
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph, dc_formula
from rules.numbers import save_dc
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.barbarian.barbarian import (
    BarbarianMulticlassBuilder,
    BarbarianCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BarbarianStormEnvironment, BarbarianSubclass2014
from rules.abilities import Skill
from content.classes.barbarian import barbarian_features
from engine.spells.spell_list import SpellPick

_STORM_SOUL_RESISTANCE = {
    BarbarianStormEnvironment.DESERT: DamageType.FIRE,
    BarbarianStormEnvironment.SEA: DamageType.LIGHTNING,
    BarbarianStormEnvironment.TUNDRA: DamageType.COLD,
}


def _flat_damage_value(barbarian_level: int) -> int:
    if barbarian_level >= 20:
        return 6
    if barbarian_level >= 15:
        return 5
    if barbarian_level >= 10:
        return 4
    if barbarian_level >= 5:
        return 3
    return 2


def _dice_damage_value(barbarian_level: int) -> str:
    if barbarian_level >= 20:
        return "4d6"
    if barbarian_level >= 15:
        return "3d6"
    if barbarian_level >= 10:
        return "2d6"
    return "1d6"


STORM_AURA_SEA_DICE = FeatureDice(
    "Sea Lightning Damage",
    (
        (3, "1d6"),
        (10, "2d6"),
        (15, "3d6"),
        (20, "4d6"),
    ),
    CharacterClass.BARBARIAN,
)


class StormAura(Feature):
    def __init__(self, environment: BarbarianStormEnvironment):
        super().__init__(
            name="Storm Aura",
            origin="Path Of The Storm Herald Barbarian Level 3",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration="While You Rage",
                range="10 Feet",
            ),
            usage_tags=["damage", "heal", "control"],
            dice=STORM_AURA_SEA_DICE,
        )
        self.environment = environment

    def calculate_dc(self, character: CharacterView) -> int:
        proficiency_bonus = character.get_proficiency_bonus()
        constitution_modifier = character.get_constitution_modifier()
        return save_dc(constitution_modifier, proficiency_bonus)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The Sea's lightning dice are in the panel below.
        return [
            Paragraph(
                "While you rage, you emanate a stormy aura 10 feet in every direction (not through Total Cover)."
            ),
            Facts(
                (
                    (
                        "Activate",
                        "When you enter your rage, and again as a Bonus Action on each of your turns",
                    ),
                    (
                        "Environment",
                        f"Desert, Sea or Tundra; change it whenever you gain a Barbarian level. You chose {self.environment.value}.",
                    ),
                    ("Save DC", dc_formula(Ability.CONSTITUTION)),
                )
            ),
            Option(
                "Desert",
                (
                    Facts(
                        (
                            (
                                "Effect",
                                "Every other creature in the aura takes Fire damage: 2; 3 at Barbarian level 5; 4 at 10; 5 at 15; 6 at 20",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Sea",
                (
                    Facts(
                        (
                            ("Target", "One other creature you can see in the aura"),
                            ("Save", "Dexterity"),
                            (
                                "Damage",
                                "Sea Lightning Damage dice (see Dice below); half on a success",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Tundra",
                (
                    Facts(
                        (
                            (
                                "Effect",
                                "Each creature of your choice in the aura gains Temporary Hit Points: 2; 3 at Barbarian level 5; 4 at 10; 5 at 15; 6 at 20",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you select this path at 3rd level, you emanate a stormy, magical aura while you rage. The aura extends 10 feet from you in every direction, but not through total cover.\n"
            "\n"
            "Your aura has an effect that activates when you enter your rage, and you can activate the effect again on each of your turns as a bonus action. Choose desert, sea, or tundra. Your aura's effect depends on that chosen environment, as detailed below. You can change your environment choice whenever you gain a level in this class.\n"
            "\n"
            "If your aura's effects require a saving throw, the DC equals 8 + your proficiency bonus + your Constitution modifier.\n"
            "\n"
            "Desert. When this effect is activated, all other creatures in your aura take 2 fire damage each. The damage increases when you reach certain levels in this class, increasing to 3 at 5th level, 4 at 10th level, 5 at 15th level, and 6 at 20th level.\n"
            "\n"
            "Sea. When this effect is activated, you can choose one other creature you can see in your aura. The target must make a Dexterity saving throw. The target takes 1d6 lightning damage on a failed save, or half as much damage on a successful one. The damage increases when you reach certain levels in this class, increasing to 2d6 at 10th level, 3d6 at 15th level, and 4d6 at 20th level.\n"
            "\n"
            "Tundra. When this effect is activated, each creature of your choice in your aura gains 2 temporary hit points, as icy spirits inure it to suffering. The temporary hit points increase when you reach certain levels in this class, increasing to 3 at 5th level, 4 at 10th level, 5 at 15th level, and 6 at 20th level.\n"
            "\n"
            f"You have chosen the {self.environment.value} environment."
        )
        level = character.get_class_level(CharacterClass.BARBARIAN)
        description += f"\nRight now: Desert {2 + (level >= 5) + (level >= 10) + (level >= 15) + (level >= 20)} fire damage; Sea {1 + (level >= 10) + (level >= 15) + (level >= 20)}d6 lightning damage; Tundra {2 + (level >= 5) + (level >= 10) + (level >= 15) + (level >= 20)} temporary hit points; save DC {self.calculate_dc(character)}."
        return description


class StormSoul(Feature):
    def __init__(self, environment: BarbarianStormEnvironment):
        super().__init__(
            name="Storm Soul",
            origin="Path Of The Storm Herald Barbarian Level 6",
            usage_tags=["utility", "buff"],
        )
        self.environment = environment

    def apply(self, ledger_writer: LedgerWriter):
        # Desert: fire, Sea: lightning, Tundra: cold resistance - always on,
        # "even when your aura isn't active".
        DamageResistance(_STORM_SOUL_RESISTANCE[self.environment]).apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        options = (
            (
                "Desert",
                (
                    ("Resistance", "Fire damage"),
                    ("Heat", "You ignore the effects of extreme heat"),
                    (
                        "Ignite",
                        "Action: touch a flammable object no one else is wearing or carrying to set it on fire",
                    ),
                ),
            ),
            (
                "Sea",
                (
                    ("Resistance", "Lightning damage"),
                    (
                        "Water",
                        "You can breathe underwater and have a swimming speed of 30 feet",
                    ),
                ),
            ),
            (
                "Tundra",
                (
                    ("Resistance", "Cold damage"),
                    ("Cold", "You ignore the effects of extreme cold"),
                    (
                        "Freeze",
                        "Action: touch water to turn a 5-foot cube of it into ice for 1 minute; fails if a creature is in the cube",
                    ),
                ),
            ),
        )
        chosen = self.environment.value
        return [
            Paragraph(
                "Benefits of your Storm Aura environment, even when the aura isn't active."
            ),
            *(
                Option(
                    f"{name} (your environment)" if name == chosen else name,
                    (Facts(rows),),
                )
                for name, rows in options
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The storm grants you benefits even when your aura isn't active. The benefits are based on the environment you chose for your Storm Aura.\n"
            "\n"
            "Desert. You gain resistance to fire damage, and you don't suffer the effects of extreme heat, as described in the Dungeon Master's Guide. Moreover, as an action, you can touch a flammable object that isn't being worn or carried by anyone else and set it on fire.\n"
            "\n"
            "Sea. You gain resistance to lightning damage, and you can breathe underwater. You also gain a swimming speed of 30 feet.\n"
            "\n"
            "Tundra. You gain resistance to cold damage, and you don't suffer the effects of extreme cold, as described in the Dungeon Master's Guide. Moreover, as an action, you can touch water and turn a 5-foot cube of it into ice, which melts after 1 minute. This action fails if a creature is in the cube.\n"
            "\n"
            f"You have chosen the {self.environment.value} environment, so you gain that environment's benefits."
        )
        return description


class ShieldingStorm(Feature):
    def __init__(self):
        super().__init__(
            name="Shielding Storm",
            origin="Path Of The Storm Herald Barbarian Level 10",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Use your mastery of the storm to protect others."),
            Facts(
                (
                    (
                        "Effect",
                        "Each creature of your choice in your Storm Aura has the damage Resistance you gained from Storm Soul",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You learn to use your mastery of the storm to protect others. Each creature of your choice has the damage resistance you gained from the Storm Soul feature while the creature is in your Storm Aura."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY


class RagingStorm(Feature):
    def __init__(self, environment: BarbarianStormEnvironment):
        super().__init__(
            name="Raging Storm",
            origin="Path Of The Storm Herald Barbarian Level 14",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["damage", "control"],
        )
        self.environment = environment

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        options = (
            (
                "Desert",
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "Right after a creature in your aura hits you with an attack",
                    ),
                    (
                        "Save",
                        "Dexterity. Failed: Fire damage equal to half your Barbarian level.",
                    ),
                ),
            ),
            (
                "Sea",
                (
                    ("Action", "Reaction"),
                    ("Trigger", "You hit a creature in your aura with an attack"),
                    ("Save", "Strength. Failed: knocked prone."),
                ),
            ),
            (
                "Tundra",
                (
                    ("Trigger", "Whenever your Storm Aura's effect activates"),
                    ("Target", "One creature you can see in the aura"),
                    (
                        "Save",
                        "Strength. Failed: its speed is 0 until the start of your next turn.",
                    ),
                ),
            ),
        )
        chosen = self.environment.value
        return [
            Paragraph(
                "Your storm lashes out at foes, based on your Storm Aura environment."
            ),
            Facts((("Save DC", dc_formula(Ability.CONSTITUTION)),)),
            *(
                Option(
                    f"{name} (your environment)" if name == chosen else name,
                    (Facts(rows),),
                )
                for name, rows in options
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "The power of the storm you channel grows mightier, lashing out at your foes. The effect is based on the environment you chose for your Storm Aura.\n"
            "\n"
            "Desert. Immediately after a creature in your aura hits you with an attack, you can use your reaction to force that creature to make a Dexterity saving throw. On a failed save, the creature takes fire damage equal to half your Barbarian level.\n"
            "\n"
            "Sea. When you hit a creature in your aura with an attack, you can use your reaction to force that creature to make a Strength saving throw. On a failed save, the creature is knocked prone, as if struck by a wave.\n"
            "\n"
            "Tundra. Whenever the effect of your Storm Aura is activated, you can choose one creature you can see in the aura. That creature must succeed on a Strength saving throw, or its speed is reduced to 0 until the start of your next turn, as magical frost covers it.\n"
            "\n"
            f"You have chosen the {self.environment.value} environment, so you gain that environment's benefit."
        )
        return description


@attr.dataclass
class BarbarianStormHeraldLevel3(class_builder.SubclassLevel3):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            StormAura(environment=self.environment),
            extends=barbarian_features.Rage,
        )


@attr.dataclass
class BarbarianStormHeraldLevel6(class_builder.SubclassLevel6):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(StormSoul(environment=self.environment))


@attr.dataclass
class BarbarianStormHeraldLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ShieldingStorm())


@attr.dataclass
class BarbarianStormHeraldLevel14(class_builder.SubclassLevel14):
    environment: BarbarianStormEnvironment

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(RagingStorm(environment=self.environment))


class BarbarianStormHeraldCustomStarterClassArgs(BarbarianCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BarbarianSubclass2014.PATH_OF_THE_STORM_HERALD.value,
            skills=skills,
        )


class BarbarianStormHeraldMulticlassBuilder(BarbarianMulticlassBuilder):

    def __init__(
        self,
        barbarian_level_features: class_builder.BaseClassLevelFeatures,
        barbarian_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            barbarian_level_features=barbarian_level_features,
            barbarian_level=barbarian_level,
            subclass=BarbarianSubclass2014.PATH_OF_THE_STORM_HERALD.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=BarbarianSubclass2014.PATH_OF_THE_STORM_HERALD,
    character_class=CharacterClass.BARBARIAN,
    args_class=BarbarianStormHeraldCustomStarterClassArgs,
    levels={
        3: BarbarianStormHeraldLevel3,
        6: BarbarianStormHeraldLevel6,
        10: BarbarianStormHeraldLevel10,
        14: BarbarianStormHeraldLevel14,
    },
)
