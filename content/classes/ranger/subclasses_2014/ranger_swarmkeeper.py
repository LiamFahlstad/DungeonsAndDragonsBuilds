from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
    RegainedOn,
    FeatureDuration,
    TimeUnit,
)
from rules.numbers import MAX_PROFICIENCY_BONUS, levels_gained, proficiency_bonus
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from rules.abilities import Ability
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.ranger.ranger import (
    RangerMulticlassBuilder,
    RangerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RangerSubclass2014, CharacterClass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class GatheredSwarm(Feature):
    def __init__(self):
        super().__init__(
            name="Gathered Swarm",
            origin="Swarmkeeper Ranger Level 3",
            usage_tags=["damage", "control", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Intangible nature spirits swarm around you in your space (insects, twig blights, birds or pixies: your choice or a d4)."
            ),
            Facts(
                (
                    (
                        "Trigger",
                        "Once on each of your turns, right after you hit a creature with an attack",
                    ),
                )
            ),
            Option(
                "Choose one",
                (
                    Table(
                        ("Assist", "Effect"),
                        (
                            ("Sting", "The target takes 1d6 piercing damage"),
                            (
                                "Push",
                                f"The target makes a Strength save against your spell save DC ({dc_formula(Ability.WISDOM)}) or is moved up to 15 feet horizontally in a direction of your choice",
                            ),
                            (
                                "Lift",
                                "You're moved 5 feet horizontally in a direction of your choice",
                            ),
                        ),
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "At 3rd level, a swarm of intangible nature spirits has bonded itself to you and can assist you in battle. While you're alive, the swarm remains in your space, crawling on you or flying and skittering around you within your space. You determine its appearance, or you generate its appearance by rolling on the Swarm Appearance table.\n"
            "Swarm Appearance\n"
            "d4\tAppearance\n"
            "1\tSwarming insects\n"
            "2\tMiniature twig blights\n"
            "3\tFluttering birds\n"
            "4\tPlayful pixies\n"
            "Once on each of your turns, you can cause the swarm to assist you in one of the following ways, immediately after you hit a creature with an attack:\n"
            "    * The attack's target takes 1d6 piercing damage from the swarm.\n"
            "    * The attack's target must succeed on a Strength saving throw against your spell save DC or be moved by the swarm up to 15 feet horizontally in a direction of your choice.\n"
            "    * You are moved by the swarm 5 feet horizontally in a direction of your choice."
        )
        return description


class SwarmkeeperMagic(Feature):
    def __init__(self):
        super().__init__(name="Swarmkeeper Magic", origin="Swarmkeeper Ranger Level 3")

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Mage Hand",
                        "You learn it if you don't already know it; the hand takes the form of your swarming nature spirits",
                    ),
                    ("Learned", "The spells below, from the Ranger level shown"),
                    (
                        "Spells known",
                        "They're Ranger spells for you but don't count against your Ranger spells known",
                    ),
                )
            ),
            Table(
                ("Ranger level", "Spells"),
                (
                    ("3", "Faerie Fire, Mage Hand"),
                    ("5", "Web"),
                    ("9", "Gaseous Form"),
                    ("13", "Arcane Eye"),
                    ("17", "Insect Plague"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Also at 3rd level, you learn the Mage Hand cantrip if you don't already know it. When you cast it, the hand takes the form of your swarming nature spirits.\n"
            "\n"
            "You also learn an additional spell of 1st level or higher when you reach certain levels in this class, as shown in the Swarmkeeper Spells table. Each spell counts as a ranger spell for you, but it doesn't count against the number of ranger spells you know.\n"
            "Swarmkeeper Spells\n"
            "Ranger Level\tSpell\n"
            "3rd\tFaerie Fire, Mage Hand\n"
            "5th\tWeb\n"
            "9th\tGaseous Form\n"
            "13th\tArcane Eye\n"
            "17th\tInsect Plague"
        )
        return description


class WrithingTide(Feature):
    def __init__(self):
        super().__init__(
            name="Writhing Tide",
            origin="Swarmkeeper Ranger Level 7",
            activation=FeatureActivation(
                action_type=ActionType.BONUS_ACTION,
                duration=FeatureDuration(
                    1, TimeUnit.MINUTE, or_until="Until Incapacitated"
                ),
            ),
            usage_tags=["utility"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=levels_gained(proficiency_bonus, from_level=7),
            ),
        )

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Proficiency Bonus per Long Rest) are in the panel below.
        return [
            Paragraph(
                "Condense part of your swarm into a focused mass that lifts you up."
            ),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Effect", "Fly Speed of 10 feet, and you can hover"),
                    ("Duration", "1 minute, or until you're Incapacitated"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Beginning at 7th level, you can condense part of your swarm into a focused mass that lifts you up. As a bonus action, you gain a flying speed of 10 feet and can hover. This effect lasts for 1 minute or until you are incapacitated.\n"
            "\n"
            "You can use this feature a number of times equal to your proficiency bonus, and you regain all expended uses when you finish a long rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class MightySwarm(Feature):
    def __init__(self):
        super().__init__(
            name="Mighty Swarm",
            origin="Swarmkeeper Ranger Level 11",
            usage_tags=["buff", "control", "damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your Gathered Swarm grows mightier."),
            Facts(
                (
                    ("Damage", "Gathered Swarm's damage increases to 1d8"),
                    (
                        "Prone",
                        "A creature that fails its save against being moved by the swarm can also be knocked Prone",
                    ),
                    (
                        "Cover",
                        "When the swarm moves you, you have Half Cover until the start of your next turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "At 11th level, your Gathered Swarm grows mightier in the following ways:\n"
            "    * The damage of Gathered Swarm increases to 1d8.\n"
            "    * If a creature fails its saving throw against being moved by the Gathered Swarm, you can also cause the swarm to knock the creature prone.\n"
            "    * When you are moved by Gathered Swarm, it gives you half cover until the start of your next turn."
        )
        return description


class SwarmingDispersal(Feature):
    def __init__(self):
        super().__init__(
            name="Swarming Dispersal",
            origin="Swarmkeeper Ranger Level 15",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["buff", "utility"],
            uses=FeatureUses(
                max_uses=MAX_PROFICIENCY_BONUS,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your proficiency bonus.",
                gained_at=levels_gained(proficiency_bonus, from_level=15),
            ),
        )

    def number_of_uses(self, character: CharacterView) -> int:
        return character.get_proficiency_bonus()

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Proficiency Bonus per Long Rest) are in the panel below.
        return [
            Paragraph("Discorporate into your swarm, avoiding danger."),
            Facts(
                (
                    ("Action", "Reaction"),
                    ("Trigger", "You take damage"),
                    ("Effect", "Resistance to that damage"),
                    (
                        "Teleport",
                        "You vanish into your swarm and reappear in an unoccupied space you can see within 30 feet",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach 15th level, you can discorporate into your swarm, avoiding danger. When you take damage, you can use your reaction to give yourself resistance to that damage. You vanish into your swarm and then teleport to an unoccupied space that you can see within 30 feet of you, where you reappear with the swarm.\n"
            "\n"
            "You can use this feature a number of times equal to your proficiency bonus, and you regain all expended uses when you finish a long rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class RangerSwarmkeeperLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(GatheredSwarm())
        data.add_feature(SwarmkeeperMagic())
        data.add_cantrip(Spells.MageHand)
        data.add_spell(Spells.FaerieFire)


@attr.dataclass
class RangerSwarmkeeperLevel5(class_builder.SubclassLevel5):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.Web)


@attr.dataclass
class RangerSwarmkeeperLevel7(class_builder.SubclassLevel7):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(WrithingTide())


@attr.dataclass
class RangerSwarmkeeperLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.GaseousForm)


@attr.dataclass
class RangerSwarmkeeperLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            MightySwarm(),
            extends=GatheredSwarm,
        )


@attr.dataclass
class RangerSwarmkeeperLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ArcaneEye)


@attr.dataclass
class RangerSwarmkeeperLevel15(class_builder.SubclassLevel15):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SwarmingDispersal())


@attr.dataclass
class RangerSwarmkeeperLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.InsectPlague)


class RangerSwarmkeeperCustomStarterClassArgs(RangerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RangerSubclass2014.SWARMKEEPER.value,
            skills=skills,
        )


class RangerSwarmkeeperMulticlassBuilder(RangerMulticlassBuilder):

    def __init__(
        self,
        ranger_level_features: class_builder.BaseClassLevelFeatures,
        ranger_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            ranger_level_features=ranger_level_features,
            ranger_level=ranger_level,
            subclass=RangerSubclass2014.SWARMKEEPER.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RangerSubclass2014.SWARMKEEPER,
    character_class=CharacterClass.RANGER,
    args_class=RangerSwarmkeeperCustomStarterClassArgs,
    levels={
        3: RangerSwarmkeeperLevel3,
        5: RangerSwarmkeeperLevel5,
        7: RangerSwarmkeeperLevel7,
        9: RangerSwarmkeeperLevel9,
        11: RangerSwarmkeeperLevel11,
        13: RangerSwarmkeeperLevel13,
        15: RangerSwarmkeeperLevel15,
        17: RangerSwarmkeeperLevel17,
    },
)
