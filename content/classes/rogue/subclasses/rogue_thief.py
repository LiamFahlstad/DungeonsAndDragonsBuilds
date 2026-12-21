from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureTrigger,
)
from engine.character.view import CharacterView
from combat_effects.combat_effect import CombatEffect
from combat_effects.modifiers import Movement
from engine.features.feature_text import Block, Facts, Option, Paragraph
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


class FastHands(Feature):
    def __init__(self):
        super().__init__(
            name="Fast Hands",
            origin="Thief Rogue Level 3",
            activation=FeatureActivation(action_type=ActionType.BONUS_ACTION),
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("As a Bonus Action, do one of the following:"),
            Facts(
                (
                    (
                        "Sleight of Hand",
                        "Make a Dexterity (Sleight of Hand) check to pick a lock or disarm a trap with Thieves' Tools, or to pick a pocket",
                    ),
                    (
                        "Use an Object",
                        "Take the Utilize action, or the Magic action to use a magic item that requires an action",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "As a Bonus Action, you can do one of the following.\n"
            "Sleight of Hand. Make a Dexterity (Sleight of Hand) check to pick a lock or disarm a trap with Thieves' Tools or to pick a pocket.\n"
            "Use an Object. Take the Utilize action, or take the Magic action to use a magic item that requires an action."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.OBJECT

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # A Sleight of Hand check, the Utilize action or a magic item's Magic
        # action as a Bonus Action: nothing to put on a creature (an item's
        # own row is the item's).
        return []


class SecondStoryWork(Feature):
    def __init__(self):
        super().__init__(
            name="Second Story Work",
            origin="Thief Rogue Level 3",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff", "utility"],
        )

    def movement(self, character: CharacterView) -> Movement:
        return Movement(climbs=True)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Climber", "A Climb Speed equal to your Speed"),
                    (
                        "Jumper",
                        "Determine your jump distance with Dexterity instead of Strength",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You've trained to get into especially hard-to-reach places, granting you these benefits.\n"
            "Climber. You gain a Climb Speed equal to your Speed.\n"
            "Jumper. You can determine your jump distance using your Dexterity rather than your Strength."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # The Climb Speed is movement() (the battle map counts it); jumping
        # with Dexterity is the table's.
        return []


class SupremeSneak(Feature):
    def __init__(self):
        super().__init__(
            name="Supreme Sneak", origin="Thief Rogue Level 9", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Option(
                "Stealth Attack (Cunning Strike, cost 1d6)",
                (
                    Facts(
                        (
                            (
                                "Requirement",
                                "You have the Hide action's Invisible condition",
                            ),
                            (
                                "Effect",
                                "This attack doesn't end the condition if you end the turn behind Three-Quarters Cover or Total Cover",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the following Cunning Strike option.\n"
            "Stealth Attack (Cost: 1d6). If you have the Hide action's Invisible condition, this attack doesn't end that condition on you if you end the turn behind Three-Quarters Cover or Total Cover."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


class UseMagicDevice(Feature):
    def __init__(self):
        super().__init__(
            name="Use Magic Device",
            origin="Thief Rogue Level 13",
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Attunement", "Attune to up to four magic items at once"),
                    (
                        "Charges",
                        "When you use a property that expends charges, roll 1d6: on a 6 it costs no charges",
                    ),
                    (
                        "Scrolls",
                        "Use any Spell Scroll, with Intelligence as the spellcasting ability. Cantrips and level 1 spells always work; higher levels need an Intelligence (Arcana) check (DC 10 + the spell's level), and the scroll disintegrates on a failure.",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You've learned how to maximize use of magic items, granting you the following benefits.\n"
            "Attunement. You can attune to up to four magic items at once.\n"
            "Charges. Whenever you use a magic item property that expends charges, roll 1d6. On a roll of 6, you use the property without expending the charges.\n"
            "Scrolls. You can use any Spell Scroll, using Intelligence as your spellcasting ability for the spell. If the spell is a cantrip or a level 1 spell, you can cast it reliably. If the scroll contains a higher-level spell, you must first succeed on an Intelligence (Arcana) check (DC 10 plus the spell's level). On a successful check, you cast the spell from the scroll. On a failed check, the scroll disintegrates."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.OBJECT

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Attunement, charges and Spell Scrolls: the items', not a row.
        return []


class ThiefsReflexes(Feature):
    def __init__(self):
        super().__init__(
            name="Thief's Reflexes", origin="Thief Rogue Level 17", usage_tags=["buff"]
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("When", "The first round of any combat"),
                    (
                        "Effect",
                        "Take two turns: one at your normal Initiative and one at your Initiative minus 10",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "You are adept at laying ambushes and quickly escaping danger. You can take two turns during the first round of any combat. You take your first turn at your normal Initiative and your second turn at your Initiative minus 10."
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF


@attr.dataclass
class RogueThiefLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FastHands())
        data.add_feature(SecondStoryWork())


@attr.dataclass
class RogueThiefLevel9(class_builder.SubclassLevel9):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SupremeSneak(), extends=rogue_features.SneakAttack)


@attr.dataclass
class RogueThiefLevel13(class_builder.SubclassLevel13):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(UseMagicDevice())


@attr.dataclass
class RogueThiefLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ThiefsReflexes())


class RogueThiefCustomStarterClassArgs(RogueCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=RogueSubclass.THIEF.value,
            skills=skills,
        )


class RogueThiefMulticlassBuilder(RogueMulticlassBuilder):

    def __init__(
        self,
        rogue_level_features: class_builder.BaseClassLevelFeatures,
        rogue_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            rogue_level_features=rogue_level_features,
            rogue_level=rogue_level,
            subclass=RogueSubclass.THIEF.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=RogueSubclass.THIEF,
    character_class=CharacterClass.ROGUE,
    args_class=RogueThiefCustomStarterClassArgs,
    levels={
        3: RogueThiefLevel3,
        9: RogueThiefLevel9,
        13: RogueThiefLevel13,
        17: RogueThiefLevel17,
    },
)
