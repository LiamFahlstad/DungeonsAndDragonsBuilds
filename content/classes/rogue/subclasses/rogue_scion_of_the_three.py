from engine.features.feature import (
    Feature,
    FeatureUses,
    FeatureActivation,
    ActionType,
    RegainedOn,
    FeatureTarget,
    FeatureDuration,
    TimeUnit,
)
from rules.numbers import MAX_ABILITY_MODIFIER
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
from content.classes.rogue.rogue import (
    RogueMulticlassBuilder,
    RogueCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import RogueSubclass, CharacterClass
from rules.abilities import Skill
from content.classes.rogue import rogue_features
from engine.spells.spell_list import SpellPick


class Bloodthirst(Feature):
    def __init__(self):
        super().__init__(
            name="Bloodthirst",
            origin="Scion of the Three Rogue Level 3",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["damage"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Intelligence modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses (Intelligence modifier, minimum of once) are in the panel below.
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "An enemy you can see within 30 feet takes damage and is Bloodied after it, but isn't killed outright",
                    ),
                    (
                        "Effect",
                        "Teleport to an unoccupied space you can see within 5 feet of that enemy, then make one melee attack",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When an enemy you can see within 30 feet of yourself takes damage and is Bloodied after taking that damage but not killed outright, you can take a Reaction and teleport to an unoccupied space you can see within 5 feet of that enemy. You can then make one melee attack. You can use this feature a number of times based on your Intelligence modifier, and you regain all expended uses when you finish a Long Rest."
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.LONG_REST

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_intelligence_modifier())


class DreadAllegiance(Feature):
    def __init__(self):
        super().__init__(
            name="Dread Allegiance",
            origin="Scion of the Three Rogue Level 3",
            usage_tags=["buff", "utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Choose one of the Dead Three for a damage Resistance and a cantrip. You can change your choice when you finish a Long Rest."
            ),
            Facts((("Cantrip spellcasting ability", "Intelligence"),)),
            Table(
                ("God", "Damage Resistance", "Cantrip"),
                (
                    ("Bane", "Psychic", "Minor Illusion"),
                    ("Bhaal", "Poison", "Blade Ward"),
                    ("Myrkul", "Necrotic", "Chill Touch"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Choose one of the Dead Three: Bane, Bhaal, or Myrkul. You gain Resistance to one type of damage and the ability to cast a cantrip, as detailed in the table below; Intelligence is your spellcasting ability for this cantrip. When you finish a Long Rest, you can change your choice.\n"
            "God	Damage Resistance	Cantrip\n"
            "Bane	Psychic	Minor Illusion\n"
            "Bhaal	Poison	Blade Ward\n"
            "Myrkul	Necrotic	Chill Touch"
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class StrikeFear(Feature):
    def __init__(self):
        super().__init__(
            name="Strike Fear",
            origin="Scion of the Three Rogue Level 9",
            activation=FeatureActivation(duration=FeatureDuration(1, TimeUnit.MINUTE)),
            usage_tags=["buff", "control"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Option(
                "Terrify (Cunning Strike, cost 1d6)",
                (
                    Facts(
                        (
                            (
                                "Save",
                                f"Wisdom save against your Cunning Strike DC ({dc_formula(Ability.DEXTERITY)})",
                            ),
                            ("Failed", "Frightened for 1 minute"),
                            (
                                "While Frightened",
                                "You have Advantage on attack rolls against it",
                            ),
                            (
                                "Repeat save",
                                "At the end of each of its turns, ending the effect on a success",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the following Cunning Strike option.\n"
            "Terrify (Cost: 1d6). The target must succeed on a Wisdom saving throw, or it has the Frightened condition for 1 minute. While the target is Frightened in this way, you have Advantage on attack rolls against the target.\n"
            "The Frightened target repeats the save at the end of each of its turns, ending the effect on itself on a success."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class AuraOfMalevolence(Feature):
    def __init__(self):
        super().__init__(
            name="Aura of Malevolence",
            origin="Scion of the Three Rogue Level 13",
            activation=FeatureActivation(range="10 Feet"),
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You use Bloodthirst and teleport"),
                    (
                        "Area",
                        "Each creature of your choice within 10 feet of the space you left or your destination (your choice)",
                    ),
                    (
                        "Damage",
                        "Your Intelligence modifier, of your Dread Allegiance Resistance's type; it ignores Resistance",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You radiate malignant power associated with one of the Dead Three. When you use Bloodthirst and teleport, each creature of your choice within 10 feet of either the space you left or your destination space (your choice) takes damage equal to your Intelligence modifier; the damage type is the same as the damage Resistance granted by your choice in the Dread Allegiance feature. Damage dealt by this feature ignores Resistance."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA


class DreadIncarnate(Feature):
    def __init__(self):
        super().__init__(
            name="Dread Incarnate",
            origin="Scion of the Three Rogue Level 17",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Cutthroat",
                        "Regain one expended use of Bloodthirst when you finish a Short Rest",
                    ),
                    (
                        "Murderous Intent",
                        "Treat a 1 or 2 on a Sneak Attack damage die as a 3",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the following benefits.\n"
            "Cutthroat. You regain one expended use of Bloodthirst when you finish a Short Rest.\n"
            "Murderous Intent. When you roll for your Sneak Attack damage, you can treat a roll of a 1 or 2 on the die as a 3."
        )
        return description


@attr.dataclass
class RogueScionOfTheThreeLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(Bloodthirst())
        data.add_feature(DreadAllegiance())


@attr.dataclass
class RogueScionOfTheThreeLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            StrikeFear(),
            extends=rogue_features.SneakAttack,
        )


@attr.dataclass
class RogueScionOfTheThreeLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            AuraOfMalevolence(),
            extends=Bloodthirst,
        )


@attr.dataclass
class RogueScionOfTheThreeLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(DreadIncarnate())


class RogueScionOfTheThreeCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.SCION_OF_THE_THREE.value,
            skills=skills,
        )


class RogueScionOfTheThreeMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.SCION_OF_THE_THREE.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RogueSubclass.SCION_OF_THE_THREE,
    character_class=CharacterClass.ROGUE,
    args_class=RogueScionOfTheThreeCustomStarterClassArgs,
    levels={
        3: RogueScionOfTheThreeLevel3,
        9: RogueScionOfTheThreeLevel9,
        13: RogueScionOfTheThreeLevel13,
        17: RogueScionOfTheThreeLevel17,
    },
)
