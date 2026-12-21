from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.conditions import Condition
from rules.damage import DamageType
from combat_effects.combat_effect import CombatCondition, CombatEffect, CombatHitPoints
from combat_effects.modifiers import AttackKind, ExtraDamageOnHit, Note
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
    FeatureTrigger,
)
from engine.features.improvements import ConditionImmunity
from engine.ledger.ledger_writer import LedgerWriter
from rules.dice import Dice
from rules.numbers import MAX_ABILITY_MODIFIER
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts, Paragraph, Table, dc_formula
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.druid.druid import (
    DruidMulticlassBuilder,
    DruidCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import DruidSubclass2014
from rules.abilities import Skill
from content.classes.druid import druid_features
from engine.spells.spell_list import SpellPick


class CircleSporesSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Circle of Spores Spells", origin="Circle of Spores Druid Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Your symbiotic link to fungi and the cycle of life and death grants you spells."
            ),
            Facts(
                (
                    ("Cantrip", "Chill Touch"),
                    ("Always prepared", "The spells below, from the Druid level shown"),
                    ("Prepared limit", "They don't count against your prepared spells"),
                    (
                        "Spell list",
                        "They're Druid spells for you, even if not on the Druid list",
                    ),
                )
            ),
            Table(
                ("Druid level", "Spells"),
                (
                    ("3", "Blindness/Deafness, Gentle Repose"),
                    ("5", "Animate Dead, Gaseous Form"),
                    ("7", "Blight, Confusion"),
                    ("9", "Cloudkill, Contagion"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your symbiotic link to fungi and your ability to tap into the cycle of life and death grants you access to certain spells. You learn the Chill Touch cantrip.\n"
            "At 3rd, 5th, 7th, and 9th level you gain access to the spells listed for that level in the Circle of Spores Spells table. Once you gain access to one of these spells, you always have it prepared, and it doesn't count against the number of spells you can prepare each day. If you gain access to a spell that doesn't appear on the druid spell list, the spell is nonetheless a druid spell for you.\n"
            "Circle of Spores Spells\n"
            "Druid Level\tCircle Spells\n"
            "3rd\tBlindness/Deafness, Gentle Repose\n"
            "5th\tAnimate Dead, Gaseous Form\n"
            "7th\tBlight, Confusion\n"
            "9th\tCloudkill, Contagion"
        )
        return description


def halo_of_spores_die(character: CharacterView) -> Dice:
    """1d4, rising to 1d6/1d8/1d10 at Druid levels 6/10/14."""
    return HALO_OF_SPORES_DICE.at(character)


HALO_OF_SPORES_DICE = FeatureDice(
    "Halo of Spores Damage",
    (
        (3, "1d4"),
        (6, "1d6"),
        (10, "1d8"),
        (14, "1d10"),
    ),
    CharacterClass.DRUID,
)


class HaloOfSpores(Feature):
    def __init__(self):
        super().__init__(
            name="Halo of Spores",
            origin="Circle of Spores Druid Level 3",
            activation=FeatureActivation(
                action_type=ActionType.REACTION, range="10 Feet"
            ),
            usage_tags=["damage"],
            dice=HALO_OF_SPORES_DICE,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The damage dice are in the panel below.
        return [
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "A creature you can see moves within 10 feet of you or starts its turn there",
                    ),
                    (
                        "Save",
                        f"Constitution save against your spell save DC ({dc_formula(Ability.WISDOM)})",
                    ),
                    (
                        "Failed",
                        "Halo of Spores Damage dice (see Dice below) necrotic damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You are surrounded by invisible, necrotic spores that are harmless until you unleash them on a creature nearby. When a creature you can see moves into a space within 10 feet of you or starts its turn there, you can use your reaction to deal necrotic damage to that creature unless it succeeds on a Constitution saving throw against your spell save DC.\n"
            "Halo of Spores Damage by Druid Level\n"
            "Druid Level\tDamage\n"
            "2nd-5th\t1d4\n"
            "6th-9th\t1d6\n"
            "10th-13th\t1d8\n"
            "14th-20th\t1d10\n"
            f"Right now: {halo_of_spores_die(character)} necrotic damage."
        )
        return description

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.WISDOM)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY


class SymbioticEntity(Feature):
    def __init__(self):
        super().__init__(
            name="Symbiotic Entity",
            origin="Circle of Spores Druid Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(10, TimeUnit.MINUTE),
            ),
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Awaken your spores instead of taking a beast form."),
            Facts(
                (
                    ("Action", "Action"),
                    ("Cost", "One use of Wild Shape"),
                    ("Temporary HP", "4 x Druid level"),
                    (
                        "Duration",
                        "10 minutes, until those temporary hit points are gone, or until you use Wild Shape again",
                    ),
                    ("Halo of Spores", "Roll its damage die twice and add both"),
                    (
                        "Melee",
                        "Your melee weapon attacks deal an extra 1d6 necrotic damage",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the ability to channel magic into your spores. As an action, you can expend a use of your Wild Shape feature to awaken those spores, rather than transforming into a beast form, and you gain temporary hit points equal to 4 times your Druid level. While this feature is active, you gain the following benefits:\n"
            "    * When you deal your Halo of Spores damage, roll the damage die a second time and add it to the total.\n"
            "    * Your melee weapon attacks deal an extra 1d6 necrotic damage to any target they hit.\n"
            "These benefits last for 10 minutes, until you lose all these temporary hit points, or until you use your Wild Shape again.\n"
            f"Right now: {4 * character.get_class_level(CharacterClass.DRUID)} temporary hit points."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.SELF

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Symbiotic Entity extends Wild Shape, so using it spends Wild
        # Shape's use.
        druid_level = character.get_class_level(CharacterClass.DRUID)
        return [
            CombatEffect(
                targets_self=True,
                temp_hp=CombatHitPoints(Dice(bonus=4 * druid_level)),
                conditions=(
                    CombatCondition(
                        "Symbiotic Entity",
                        duration_seconds=10 * 60,
                        modifiers=(
                            ExtraDamageOnHit(
                                "1d6",
                                DamageType.NECROTIC,
                                AttackKind.WEAPON,
                                when="it's a melee weapon attack",
                            ),
                            Note("Halo of Spores rolls its damage die twice"),
                        ),
                    ),
                ),
                notes=(
                    "It ends early when these Temporary Hit Points are gone or"
                    " you use Wild Shape again: take the badge off then.",
                ),
            )
        ]


class FungalInfestation(Feature):
    def __init__(self):
        super().__init__(
            name="Fungal Infestation",
            origin="Circle of Spores Druid Level 6",
            activation=FeatureActivation(
                action_type=ActionType.REACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
                range="10 Feet",
            ),
            usage_tags=["utility", "summon"],
            uses=FeatureUses(
                max_uses=MAX_ABILITY_MODIFIER,
                regain_all=RegainedOn.LONG_REST,
                current_formula="Current amount: equal to your Wisdom modifier.",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # Uses are in the panel below.
        return [
            Paragraph("Your spores animate the fallen."),
            Facts(
                (
                    ("Action", "Reaction"),
                    (
                        "Trigger",
                        "A Small or Medium beast or humanoid dies within 10 feet of you",
                    ),
                    (
                        "Effect",
                        "It rises with 1 hit point as a Zombie (Monster Manual) for 1 hour, then collapses and dies",
                    ),
                    (
                        "In combat",
                        "It acts right after you, obeys your mental commands, and can only take the Attack action (one melee attack)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Your spores gain the ability to infest a corpse and animate it. If a beast or a humanoid that is Small or Medium dies within 10 feet of you, you can use your reaction to animate it, causing it to stand up immediately with 1 hit point. The creature uses the Zombie stat block in the Monster Manual. It remains animate for 1 hour, after which time it collapses and dies.\n"
            "In combat, the zombie's turn comes immediately after yours. It obeys your mental commands, and the only action it can take is the Attack action, making one melee attack.\n"
            "You can use this feature a number of times equal to your Wisdom modifier (minimum of once), and you regain all expended uses of it when you finish a long rest."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ALLY

    def number_of_uses(self, character: CharacterView) -> int:
        return max(1, character.get_wisdom_modifier())


class SpreadingSpores(Feature):
    def __init__(self):
        super().__init__(
            name="Spreading Spores",
            origin="Circle of Spores Druid Level 10",
            usage_tags=["damage"],
            activation=FeatureActivation(
                action_type="bonus_action",
                duration=FeatureDuration(1, TimeUnit.MINUTE),
                range="30 Feet (10-Foot Cube)",
            ),
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "Seed an area with deadly spores while Symbiotic Entity is active."
            ),
            Facts(
                (
                    ("Action", "Bonus Action"),
                    ("Range", "30 feet"),
                    ("Area", "10-foot cube"),
                    (
                        "Duration",
                        "1 minute; ends early if you use this again, dismiss it (bonus action), or Symbiotic Entity ends",
                    ),
                    (
                        "Trigger",
                        "A creature moves into the cube or starts its turn there",
                    ),
                    (
                        "Save",
                        f"Constitution save against your spell save DC ({dc_formula(Ability.WISDOM)}). Failed: your Halo of Spores damage (at most once per turn).",
                    ),
                    ("Meanwhile", "You can't use your Halo of Spores reaction"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the ability to seed an area with deadly spores. As a bonus action while your Symbiotic Entity feature is active, you can hurl spores up to 30 feet away, where they swirl in a 10-foot cube for 1 minute. The spores disappear early if you use this feature again, if you dismiss them as a bonus action, or if your Symbiotic Entity feature is no longer active.\n"
            "Whenever a creature moves into the cube or starts its turn there, that creature takes your Halo of Spores damage, unless the creature succeeds on a Constitution saving throw against your spell save DC. A creature can take this damage no more than once per turn.\n"
            "While the cube of spores persists, you can't use your Halo of Spores reaction."
        )
        return description

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.WISDOM)


class FungalBody(Feature):
    def __init__(self):
        super().__init__(
            name="Fungal Body",
            origin="Circle of Spores Druid Level 14",
            trigger=FeatureTrigger.PASSIVE,
            usage_tags=["buff"],
        )
        self._immunities = [
            ConditionImmunity(Condition.BLINDED),
            ConditionImmunity(Condition.DEAFENED),
            ConditionImmunity(Condition.FRIGHTENED),
            ConditionImmunity(Condition.POISONED),
        ]

    def apply(self, ledger_writer: LedgerWriter):
        for immunity in self._immunities:
            immunity.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("The fungal spores in your body alter you."),
            Facts(
                (
                    (
                        "Condition immunity",
                        "Blinded, Deafened, Frightened and Poisoned",
                    ),
                    (
                        "Critical Hits",
                        "Any Critical Hit against you counts as a normal hit, unless you're Incapacitated",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "The fungal spores in your body alter you: you can't be blinded, deafened, frightened, or poisoned, and any critical hit against you counts as a normal hit instead, unless you're incapacitated."
        return description


@attr.dataclass
class DruidSporesLevel3(class_builder.SubclassLevel3):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(CircleSporesSpells())
        data.add_feature(HaloOfSpores())
        data.add_feature(SymbioticEntity(), extends=druid_features.WildShape)


@attr.dataclass
class DruidSporesLevel6(class_builder.SubclassLevel6):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FungalInfestation())


@attr.dataclass
class DruidSporesLevel10(class_builder.SubclassLevel10):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            SpreadingSpores(),
            extends=SymbioticEntity,
        )


@attr.dataclass
class DruidSporesLevel14(class_builder.SubclassLevel14):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FungalBody())


class DruidSporesCustomStarterClassArgs(DruidCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=DruidSubclass2014.SPORES.value,
            skills=skills,
        )


class DruidSporesMulticlassBuilder(DruidMulticlassBuilder):

    def __init__(
        self,
        druid_level_features: class_builder.BaseClassLevelFeatures,
        druid_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            druid_level_features=druid_level_features,
            druid_level=druid_level,
            subclass=DruidSubclass2014.SPORES.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=DruidSubclass2014.SPORES,
    character_class=CharacterClass.DRUID,
    args_class=DruidSporesCustomStarterClassArgs,
    levels={
        3: DruidSporesLevel3,
        6: DruidSporesLevel6,
        10: DruidSporesLevel10,
        14: DruidSporesLevel14,
    },
)
