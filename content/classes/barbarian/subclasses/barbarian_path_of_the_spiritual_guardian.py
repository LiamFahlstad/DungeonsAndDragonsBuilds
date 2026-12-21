from rules.classes import CharacterClass
from rules.abilities import Ability
from engine.features.feature import (
    RegainedOn,
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTarget,
    FeatureUses,
)
from content.classes.barbarian.barbarian_features import get_rage_damage_bonus
from engine.character.known_spells import FeatureSpell
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Option, Paragraph
from content.spells import spell_classes as Spells
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.barbarian.barbarian import (
    BarbarianMulticlassBuilder,
    BarbarianCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import BarbarianSubclass
from rules.abilities import Skill
from content.classes.barbarian import barbarian_features
from engine.spells.spell_list import SpellPick


class SpiritualProtectors(Feature):
    def __init__(self):
        super().__init__(
            name="Spiritual Protectors",
            origin="Path Of The Spiritual Guardian Barbarian Level 3",
            usage_tags=["damage", "control"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "While your Rage is active, when you hit a creature with a weapon or an Unarmed Strike, the spirits cause one of these effects of your choice:"
            ),
            Option(
                "Distract",
                (
                    Facts(
                        (
                            (
                                "Effect",
                                "Until the start of your next turn, the target has Disadvantage on attack rolls against anyone other than you or another Barbarian with this feature",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Hinder",
                (
                    Facts(
                        (
                            (
                                "Effect",
                                "Activate the Slow mastery property in addition to a different mastery property you're using with that weapon",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Strike",
                (
                    Facts(
                        (
                            (
                                "Damage",
                                "An extra 1d4 Cold, Fire or Lightning damage (your choice)",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your Rage summons spectral warriors to your aid. While your Rage is active, when you hit a creature with a weapon or an Unarmed Strike, that creature becomes a target of the spirits, which cause one of the following effects of your choice.\n"
            "Distract. Until the start of your next turn, the target has Disadvantage on attack rolls against targets other than you or another Barbarian who has this feature.\n"
            "Hinder. You can activate the Slow mastery property in addition to a different mastery property you're using with that weapon.\n"
            "Strike. The target takes an extra 1d4 damage, which can be Cold, Fire, or Lightning damage (your choice)."
        )
        return description


class SpiritShield(Feature):
    def __init__(self):
        super().__init__(
            name="Spirit Shield",
            origin="Path Of The Spiritual Guardian Barbarian Level 6",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="30 Feet"
            ),
            usage_tags=["buff"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your guardian spirits protect those you defend."),
            Facts(
                (
                    ("Action", "Reaction, while your Rage is active"),
                    (
                        "Trigger",
                        "Another creature you can see within 30 feet of you takes damage",
                    ),
                    (
                        "Effect",
                        "Reduce that damage by the total of d6s equal to your Rage Damage bonus",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        level = character.get_class_level(CharacterClass.BARBARIAN)
        description = (
            "Your guardian spirits can provide supernatural protection to those you defend. While your Rage is active, when another creature you can see within 30 feet of you takes damage, you can take a Reaction to reduce that damage. To determine the amount the damage is reduced by, roll a number of d6s equal to your Rage Damage bonus, and add them together.\n"
            f"Right now: {get_rage_damage_bonus(level)}d6."
        )
        return description


class ConsultTheSpirits(Feature):
    def __init__(self):
        super().__init__(
            name="Consult the Spirits",
            origin="Path Of The Spiritual Guardian Barbarian Level 10",
            usage_tags=["utility"],
            uses=FeatureUses(max_uses=1, regain_all=RegainedOn.SHORT_OR_LONG_REST),
        )

    def granted_spells(self) -> list[FeatureSpell]:
        ruling = "No spell slot or Material components; once per Short or Long Rest (either spell)"
        return [
            FeatureSpell(Spells.Augury, Ability.WISDOM, ruling),
            FeatureSpell(Spells.Clairvoyance, Ability.WISDOM, ruling),
        ]

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The once-per-rest box is in the panel below.
        return [
            Paragraph("You consult with your guardian spirits."),
            Facts(
                (
                    (
                        "Spells",
                        "Augury or Clairvoyance, without a spell slot or Material components",
                    ),
                    (
                        "Clairvoyance",
                        "Instead of a spherical sensor, one of your guardian spirits is invisibly summoned to the chosen location",
                    ),
                    ("Spellcasting ability", "Wisdom"),
                    ("Recharge", "Once per Short or Long Rest"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the ability to consult with your guardian spirits. When you do so, you cast the Augury or Clairvoyance spell without expending a spell slot or needing Material components. Rather than creating a spherical sensor, this use of Clairvoyance invisibly summons one of your guardian spirits to the chosen location. Wisdom is your spellcasting ability for these spells.\n"
            "After you cast either spell in this way, you can't use this feature again until you finish a Short or Long Rest."
        )
        return description


class SpiritsFury(Feature):
    def __init__(self):
        super().__init__(
            name="Spirits' Fury",
            origin="Path Of The Spiritual Guardian Barbarian Level 14",
            usage_tags=["damage"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your spirits hasten your attacks."),
            Facts(
                (
                    (
                        "Trigger",
                        "You roll 18-20 on the d20 for an attack roll with a Melee weapon as part of the Attack action",
                    ),
                    (
                        "Effect",
                        "Make one additional attack roll with the same weapon as part of that action",
                    ),
                    ("Limit", "Once, then not again until the start of your next turn"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "Your spirits hasten your attacks. When you make an attack roll with a Melee weapon as part of the Attack action and roll 18-20 on the d20, you can make one additional attack roll with the same weapon as part of that action. Once you use this feature, you can't do so again until the start of your next turn."
        return description


@attr.dataclass
class BarbarianSpiritualGuardianLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SpiritualProtectors(),
            extends=barbarian_features.Rage,
        )


@attr.dataclass
class BarbarianSpiritualGuardianLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SpiritShield(),
            extends=barbarian_features.Rage,
        )


@attr.dataclass
class BarbarianSpiritualGuardianLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ConsultTheSpirits())


@attr.dataclass
class BarbarianSpiritualGuardianLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(SpiritsFury())


class BarbarianSpiritualGuardianCustomStarterClassArgs(BarbarianCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=BarbarianSubclass.PATH_OF_THE_SPIRITUAL_GUARDIAN.value,
            skills=skills,
        )


class BarbarianSpiritualGuardianMulticlassBuilder(BarbarianMulticlassBuilder):

    def __init__(
        self,
        barbarian_level_features: class_builder.BaseClassLevelFeatures,
        barbarian_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            barbarian_level_features=barbarian_level_features,
            barbarian_level=barbarian_level,
            subclass=BarbarianSubclass.PATH_OF_THE_SPIRITUAL_GUARDIAN.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=BarbarianSubclass.PATH_OF_THE_SPIRITUAL_GUARDIAN,
    character_class=CharacterClass.BARBARIAN,
    args_class=BarbarianSpiritualGuardianCustomStarterClassArgs,
    levels={
        3: BarbarianSpiritualGuardianLevel3,
        6: BarbarianSpiritualGuardianLevel6,
        10: BarbarianSpiritualGuardianLevel10,
        14: BarbarianSpiritualGuardianLevel14,
    },
)
