from rules.abilities import Ability
from engine.features.feature import (
    Feature,
    FeatureActivation,
    RegainedOn,
    FeatureTarget,
)
from content.items.weapons import WeaponDamageRolls
from engine.character.view import CharacterView
from engine.features.feature_text import (
    Block,
    Facts,
    Option,
    Paragraph,
    Table,
    dc_formula,
)
from content.classes.third_caster_spellcasting import spellcasting_table
from typing import Optional
import attr
from content.classes import class_builder
from content.classes.monk.monk import MonkMulticlassBuilder, MonkCustomStarterClassArgs
from engine.character.grants import Grants
from rules.abilities import Ability, Skill
from rules.classes import MonkSubclass, CharacterClass
from content.classes import spell_slots
from content.classes.monk import monk_features
from engine.spells.spell_list import SpellPick

LEVEL_TO_MARTIAL_ARTS_DIE = {
    1: WeaponDamageRolls.D6,
    2: WeaponDamageRolls.D6,
    3: WeaponDamageRolls.D6,
    4: WeaponDamageRolls.D6,
    5: WeaponDamageRolls.D8,
    6: WeaponDamageRolls.D8,
    7: WeaponDamageRolls.D8,
    8: WeaponDamageRolls.D8,
    9: WeaponDamageRolls.D8,
    10: WeaponDamageRolls.D8,
    11: WeaponDamageRolls.D10,
    12: WeaponDamageRolls.D10,
    13: WeaponDamageRolls.D10,
    14: WeaponDamageRolls.D10,
    15: WeaponDamageRolls.D10,
    16: WeaponDamageRolls.D10,
    17: WeaponDamageRolls.D12,
    18: WeaponDamageRolls.D12,
    19: WeaponDamageRolls.D12,
    20: WeaponDamageRolls.D12,
}

LEVEL_TO_FOCUS_POINTS = {
    1: 0,
    2: 2,
    3: 3,
    4: 4,
    5: 5,
    6: 6,
    7: 7,
    8: 8,
    9: 9,
    10: 10,
    11: 11,
    12: 12,
    13: 13,
    14: 14,
    15: 15,
    16: 16,
    17: 17,
    18: 18,
    19: 19,
    20: 20,
}


class MysticArtsSpellcasting(Feature):
    def __init__(self):
        super().__init__(
            name="Spellcasting", origin="Warrior of the Mystic Arts Monk Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "You cast Sorcerer spells, with Wisdom as your spellcasting ability."
            ),
            Facts(
                (
                    ("Save DC", dc_formula(Ability.WISDOM)),
                    ("Spell attack", "Wisdom modifier + Proficiency Bonus"),
                    ("Focus", "An Arcane Focus"),
                    (
                        "Cantrips",
                        "Two Sorcerer cantrips (Blade Ward and Thunderclap recommended); a third at Monk level 10. Whenever you gain a Monk level, replace one.",
                    ),
                    (
                        "Prepared spells",
                        "As many as the table shows, of levels you have slots for, from the Sorcerer list. Start with three level 1 spells (Jump, Magic Missile and Shield recommended). Whenever you gain a Monk level, replace one.",
                    ),
                    (
                        "Spell slots",
                        "As the table below; regain all when you finish a Long Rest",
                    ),
                    (
                        "Multiclassing",
                        "With Spellcasting from another class too, add one third of your Monk levels (round down) to find your spell slots",
                    ),
                )
            ),
            Option(
                "Warrior of the Mystic Arts Spellcasting", (spellcasting_table("Monk"),)
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You have learned to cast spells. See the Player's Handbook for the rules on spellcasting. The information below details how you use those rules as a Warrior of the Mystic Arts.\n"
            "Cantrips. You know two cantrips of your choice from the Sorcerer spell list. Blade Ward and Thunderclap are recommended. Whenever you gain a Monk level, you can replace one of these cantrips with another cantrip of your choice from the Sorcerer spell list.\n"
            "When you reach Monk level 10, you learn another Sorcerer cantrip of your choice.\n"
            "Prepared Spells of Level 1+. You prepare the list of level 1+ spells that are available for you to cast with this feature. To start, choose three level 1 spells from the Sorcerer spell list. Jump, Magic Missile, and Shield are recommended. The number of spells on your list increases as you gain Monk levels, as shown in the Prepared Spells column of the Warrior of the Mystic Arts Spellcasting table. Whenever that number increases, choose additional spells from the Sorcerer spell list until the number of spells on your list matches the number on the table. The chosen spells must be of a level for which you have spell slots. For example, if you're a level 7 Monk, your list of prepared spells can include five Sorcerer spells of levels 1 and 2 in any combination.\n"
            "Changing Your Prepared Spells. Whenever you gain a Monk level, you can replace one spell on your list with another Sorcerer spell for which you have spell slots.\n"
            "Spellcasting Ability. Wisdom is your spellcasting ability for your Sorcerer spells.\n"
            "Spellcasting Focus. You can use an Arcane Focus as a Spellcasting Focus for your Sorcerer spells.\n"
            "Multiclassing. If you multiclass and have the Spellcasting feature from more than one class, add one third of your Monk levels (round down) to determine your available spell slots."
        )
        return description


class MysticFightingStyle(Feature):
    def __init__(self):
        super().__init__(
            name="Mystic Fighting Style",
            origin="Warrior of the Mystic Arts Monk Level 6",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You take the Attack action on your turn"),
                    (
                        "Effect",
                        "Replace one Unarmed Strike with a Sorcerer cantrip that has a casting time of an action",
                    ),
                    (
                        "From Monk level 17",
                        "With Flurry of Blows, replace two Unarmed Strikes with a level 1 or 2 Sorcerer spell that has a casting time of an action (Improved Mystic Fighting Style)",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you take the Attack action on your turn, you can replace one Unarmed Strike with a casting of one of your Sorcerer cantrips that has a casting time of an action."
        return description


class MysticFocus(Feature):
    def __init__(self):
        super().__init__(
            name="Mystic Focus", origin="Warrior of the Mystic Arts Monk Level 6"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Convert spell slots into Focus Points and back."),
            Option(
                "Slot into Focus Points",
                (
                    Facts(
                        (
                            ("Action", "No action required"),
                            (
                                "Gain",
                                "Regain expended Focus Points equal to the slot's level",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Focus Points into a slot",
                (
                    Facts(
                        (
                            (
                                "When",
                                "You finish a Short Rest or use Uncanny Metabolism",
                            ),
                            (
                                "Recover",
                                "One expended spell slot, no higher than level 4, by spending Focus Points",
                            ),
                        )
                    ),
                    Table(
                        ("Slot level", "Focus Point cost", "Minimum Monk level"),
                        (
                            ("1", "2", "6"),
                            ("2", "3", "7"),
                            ("3", "5", "13"),
                            ("4", "6", "19"),
                        ),
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You keep your magical power and martial focus in perfect balance, allowing you to convert spell slots into Focus Points, or convert Focus Points into spell slots.\n"
            "Converting Spell Slots to Focus Points. You can expend a spell slot to regain a number of expended Focus Points equal to the slot's level (no action required).\n"
            "Recovering Spell Slots. When you finish a Short Rest or use Uncanny Metabolism, you can transform unexpended Focus Points to recover one expended spell slot. The Recovering Spell Slots table shows the cost of recovering a spell slot of a given level, and it lists the minimum Monk level you must be to recover a slot. You can recover a spell slot no higher than level 4.\n"
            "Recovering Spell Slots\n"
            "Spell Slot Level\tFocus Point Cost\tMin. Monk Level\n"
            "1\t2\t6\n"
            "2\t3\t7\n"
            "3\t5\t13\n"
            "4\t6\t19"
        )
        return description

    def regained_on(self, character: CharacterView) -> "RegainedOn | None":
        return RegainedOn.SHORT_REST


class FocusedStrike(Feature):
    def __init__(self):
        super().__init__(
            name="Focused Strike",
            origin="Warrior of the Mystic Arts Monk Level 11",
            activation=FeatureActivation(duration="Until Start of Next Turn"),
            usage_tags=["control"],
        )

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.ENEMY

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You use Stunning Strike, whatever the save's result"),
                    (
                        "Effect",
                        "The target has Disadvantage on saving throws against your spells until the start of your next turn",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you use your Stunning Strike, whether the target succeeds or fails on the saving throw, the target has Disadvantage on saving throws against your spells until the start of your next turn."
        return description


class ImprovedMysticFightingStyle(Feature):
    def __init__(self):
        super().__init__(
            name="Improved Mystic Fighting Style",
            origin="Warrior of the Mystic Arts Monk Level 17",
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Trigger", "You use Flurry of Blows"),
                    (
                        "Effect",
                        "Replace two of its Unarmed Strikes with a level 1 or 2 Sorcerer spell that has a casting time of an action",
                    ),
                    ("Casting", "Part of the same Bonus Action as Flurry of Blows"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = "When you use Flurry of Blows, you can replace two of the Unarmed Strikes with a casting of one of your level 1 or 2 Sorcerer spells that has a casting time of an action, and you cast it as part of the same Bonus Action you use to activate Flurry of Blows."
        return description


@attr.dataclass
class MonkMysticArtsLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MysticArtsSpellcasting())


@attr.dataclass
class MonkMysticArtsLevel6(class_builder.SubclassLevel6):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(MysticFightingStyle())
        data.add_feature(MysticFocus(), extends=monk_features.MonksFocus)


@attr.dataclass
class MonkMysticArtsLevel11(class_builder.SubclassLevel11):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(FocusedStrike())


@attr.dataclass
class MonkMysticArtsLevel17(class_builder.SubclassLevel17):

    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ImprovedMysticFightingStyle(),
            extends=MysticFightingStyle,
        )


class MonkMysticArtsCustomStarterClassArgs(MonkCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
        monk_level: int,
        unarmed_strike: Ability,
    ):
        super().__init__(
            subclass=MonkSubclass.MYSTIC_ARTS.value,
            skills=skills,
            monk_level=monk_level,
            unarmed_strike=unarmed_strike,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )


class MonkMysticArtsMulticlassBuilder(MonkMulticlassBuilder):

    def __init__(
        self,
        monk_level_features: class_builder.BaseClassLevelFeatures,
        monk_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            monk_level_features=monk_level_features,
            monk_level=monk_level,
            subclass=MonkSubclass.MYSTIC_ARTS.value,
            replace_spells=replace_spells,
            caster_type=spell_slots.CasterType.THIRD_CASTER,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=MonkSubclass.MYSTIC_ARTS,
    character_class=CharacterClass.MONK,
    args_class=MonkMysticArtsCustomStarterClassArgs,
    levels={
        3: MonkMysticArtsLevel3,
        6: MonkMysticArtsLevel6,
        11: MonkMysticArtsLevel11,
        17: MonkMysticArtsLevel17,
    },
)
