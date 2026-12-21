from engine.features.feature import (
    Feature,
    FeatureActivation,
    ActionType,
    FeatureTarget,
    FeatureDice,
    FeatureDuration,
    TimeUnit,
)
from rules.abilities import Ability
from rules.classes import CharacterClass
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
from content.classes.artificer.artificer import (
    ArtificerMulticlassBuilder,
    ArtificerCustomStarterClassArgs,
)
from engine.character.grants import Grants
from rules.classes import ArtificerSubclass
from rules.abilities import Skill
from content.spells import spell_classes as Spells
from engine.spells.spell_list import SpellPick


class ToolsOfTheTrade(Feature):
    def __init__(self):
        super().__init__(
            name="Tools of the Trade",
            origin="Artillerist Artificer Level 3",
            usage_tags=["utility"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Ranged Weaponry", "Proficiency with Martial Ranged weapons"),
                    (
                        "Tool Proficiency",
                        "Woodcarver's Tools, or another type of Artisan's Tools of your choice if you already have it",
                    ),
                    ("Wand Crafting", "Crafting a magic Wand takes half the time"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You gain the following benefits.\n"
            "Ranged Weaponry. You gain proficiency with Martial Ranged weapons.\n"
            "Tool Proficiency. You gain proficiency with Woodcarver's Tools. If you already have this proficiency, you gain proficiency with one other type of Artisan's Tools of your choice.\n"
            "Wand Crafting. When you craft a magic Wand, the amount of time required to craft it is halved."
        )
        return description


class ArtilleristSpells(Feature):
    def __init__(self):
        super().__init__(
            name="Artillerist Spells", origin="Artillerist Artificer Level 3"
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph(
                "From the Artificer level shown, you always have these spells prepared."
            ),
            Table(
                ("Artificer level", "Spells"),
                (
                    ("3", "Shield, Thunderwave"),
                    ("5", "Scorching Ray, Shatter"),
                    ("9", "Fireball, Wind Wall"),
                    ("13", "Ice Storm, Wall of Fire"),
                    ("17", "Cone of Cold, Wall of Force"),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you reach an Artificer level specified in the Artillerist Spells table, you thereafter always have the listed spells prepared.\n"
            "Artillerist Spells\n"
            "Artificer Level	Spells\n"
            "3	Shield, Thunderwave\n"
            "5	Scorching Ray, Shatter\n"
            "9	Fireball, Wind Wall\n"
            "13	Ice Storm, Wall of Fire\n"
            "17	Cone of Cold, Wall of Force"
        )
        return description


CANNON_DAMAGE_DICE = FeatureDice(
    "Flamethrower and Force Ballista",
    (
        (3, "2d8"),
        (9, "3d8"),
    ),
    CharacterClass.ARTIFICER,
)
CANNON_PROTECTOR_DICE = FeatureDice(
    "Protector",
    (
        (3, "1d8"),
        (9, "2d8"),
    ),
    CharacterClass.ARTIFICER,
    note="+ Intelligence modifier (minimum of 1) Temporary Hit Points",
)


class EldritchCannon(Feature):
    def __init__(self):
        super().__init__(
            name="Eldritch Cannon",
            origin="Artillerist Artificer Level 3",
            activation=FeatureActivation(
                action_type=ActionType.ACTION,
                duration=FeatureDuration(1, TimeUnit.HOUR),
                range="5 Feet",
            ),
            usage_tags=["damage", "buff"],
            dice=[CANNON_DAMAGE_DICE, CANNON_PROTECTOR_DICE],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.INTELLIGENCE)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        # The cannon's damage and Protector dice are in the panel below.
        return [
            Paragraph("Create a magical cannon that fires on your command."),
            Facts(
                (
                    (
                        "Create",
                        "Magic action with Smith's Tools or Woodcarver's Tools: a Small or Tiny cannon in an unoccupied space on a horizontal surface within 5 feet. You choose its look, and whether you carry it or it has legs or wheels.",
                    ),
                    (
                        "Lasts",
                        "1 hour, until it drops to 0 Hit Points, or until you dismiss it (Magic action)",
                    ),
                    (
                        "Limit",
                        "One cannon at a time; once per Long Rest, or expend a spell slot to create another",
                    ),
                    (
                        "Cannon",
                        "AC 18. Hit Points 5 x Artificer level (Mending restores 2d6). Immune to Poison and Psychic damage.",
                    ),
                    (
                        "Activate",
                        "Bonus Action, within 60 feet of it: one option below; it can move up to 15 feet before or after",
                    ),
                    (
                        "Save DC",
                        f"Your spell save DC ({dc_formula(Ability.INTELLIGENCE)})",
                    ),
                )
            ),
            Option(
                "Flamethrower",
                (
                    Facts(
                        (
                            ("Area", "15-foot Cone"),
                            (
                                "Save",
                                "Dexterity. Failed: cannon damage (see Dice below) as Fire damage; half on a success. Unattended flammable objects start burning.",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Force Ballista",
                (
                    Facts(
                        (
                            ("Range", "120 feet from the cannon"),
                            (
                                "Attack",
                                "Ranged spell attack (Intelligence modifier + Proficiency Bonus)",
                            ),
                            (
                                "Hit",
                                "Cannon damage (see Dice below) as Force damage; a creature is pushed up to 5 feet away from the cannon",
                            ),
                        )
                    ),
                ),
            ),
            Option(
                "Protector",
                (
                    Facts(
                        (
                            (
                                "Area",
                                "The cannon and each creature of your choice within 10 feet of it",
                            ),
                            (
                                "Effect",
                                "Temporary Hit Points: Protector dice (see Dice below) + Intelligence modifier (minimum 1)",
                            ),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Using Smith's Tools or Woodcarver's Tools, you can take a Magic action to create a Small or Tiny Eldritch Cannon in an unoccupied space on a horizontal surface within 5 feet of yourself. The cannon's game statistics appear below. You determine its appearance, including whether you carry it or not (and your choice of legs or wheels, for the latter). It disappears if it is reduced to 0 Hit Points or after 1 hour. You can dismiss it early as a Magic action.\n"
            "Once you create a cannon, you can't do so again until you finish a Long Rest or expend a spell slot to create one. You can have only one cannon at a time and can't create one while you already have one.\n"
            "Eldritch Cannon\n"
            "Small or Tiny Object\n"
            "Armor Class: 18\n"
            "Hit Points: 5 × your Artificer level (casting Mending on the cannon restores 2d6 Hit Points to it)\n"
            "Immunities: Poison, Psychic\n"
            "Activate Cannon (Requires You to be within 60 Feet of the Cannon): As a Bonus Action, you order the cannon to use the Flamethrower, Force Ballista, or Protector option below; you can direct the cannon to move up to 15 feet before or after that option:\n"
            "Flamethrower: The cannon exhales fire in a 15-foot Cone. Each creature in that area makes a Dexterity saving throw against your spell save DC, taking 2d8 Fire damage on a failed save or half as much damage on a successful one. Flammable objects in the Cone that aren't being worn or carried start burning.\n"
            "Force Ballista: Make a ranged spell attack originating from the cannon at one creature or object within 120 feet of it. On a hit, the target takes 2d8 Force damage, and if the target is a creature, it is pushed up to 5 feet away from the cannon.\n"
            "Protector: The cannon emits a burst of positive energy that grants itself and each creature of your choice within 10 feet of it a number of Temporary Hit Points equal to 1d8 plus your Intelligence modifier (minimum of 1).\n"
            + self._current_values(character)
        )
        return description

    @staticmethod
    def _current_values(character: CharacterView) -> str:
        """The cannon's numbers at the character's level (Explosive Cannon's
        Firepower adds 1d8 to its damage rolls and to Protector's Temporary HP)."""
        artificer_level = character.get_class_level(CharacterClass.ARTIFICER)
        spell_save_dc = character.calculate_difficulty_class_for_ability(
            Ability.INTELLIGENCE
        )
        spell_attack = character.calculate_attack_bonus_for_ability(
            Ability.INTELLIGENCE
        )
        intelligence_modifier = max(1, character.get_intelligence_modifier())
        explosive = character.has_feature(ExplosiveCannon)
        damage_dice = "3d8" if explosive else "2d8"
        protector_dice = "2d8" if explosive else "1d8"
        lines = [
            f"Your cannon right now: Hit Points {5 * artificer_level} (Mending restores 2d6), Armor Class 18.",
            f"Flamethrower: DC {spell_save_dc} Dexterity save, {damage_dice} Fire damage (half on success).",
            f"Force Ballista: {spell_attack:+} to hit, {damage_dice} Force damage.",
            f"Protector: {protector_dice} + {intelligence_modifier} Temporary Hit Points.",
        ]
        if explosive:
            lines.append(
                f"Detonate (Reaction): DC {spell_save_dc} Dexterity save, 3d10 Force damage (half on success) within 20 feet."
            )
        return "\n".join(lines)


class ArcaneFirearm(Feature):
    def __init__(self):
        super().__init__(
            name="Arcane Firearm",
            origin="Artillerist Artificer Level 5",
            usage_tags=["damage"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Create",
                        "After a Long Rest, carve sigils with Woodcarver's Tools into a Rod, Staff, Wand or Martial Ranged weapon. They last until you carve them on another item.",
                    ),
                    (
                        "Focus",
                        "Use it as a Spellcasting Focus for your Artificer spells",
                    ),
                    (
                        "Damage",
                        "When you cast an Artificer spell through it, add 1d8 to one of the spell's damage rolls",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "When you finish a Long Rest, you can use Woodcarver's Tools to carve special sigils into a Rod, Staff, Wand, or Martial Ranged weapon and thereby turn it into your Arcane Firearm. The sigils disappear from the object if you later carve them on a different item. The sigils otherwise last indefinitely.\n"
            "You can use your Arcane Firearm as a Spellcasting Focus for your Artificer spells. When you cast an Artificer spell through the firearm, roll 1d8, and you gain a bonus to one of the spell's damage rolls equal to the number rolled."
        )
        return description

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.OBJECT


class ExplosiveCannon(Feature):
    def __init__(self):
        super().__init__(
            name="Explosive Cannon",
            origin="Artillerist Artificer Level 9",
            activation=FeatureActivation(action_type=ActionType.REACTION),
            usage_tags=["damage", "buff"],
        )

    def calculate_dc(self, character: CharacterView) -> int:
        return character.calculate_difficulty_class_for_ability(Ability.INTELLIGENCE)

    def target(self, character: CharacterView) -> "FeatureTarget | None":
        return FeatureTarget.AREA

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Paragraph("Your Eldritch Cannons are more destructive."),
            Facts(
                (
                    (
                        "Firepower",
                        "The cannon's damage rolls and Protector's Temporary Hit Points increase by 1d8",
                    ),
                )
            ),
            Option(
                "Detonate",
                (
                    Facts(
                        (
                            ("Action", "Reaction, within 60 feet of your cannon"),
                            ("Trigger", "Your cannon takes damage"),
                            (
                                "Area",
                                "The cannon is destroyed; each creature within 20 feet of it saves",
                            ),
                            (
                                "Save",
                                f"Dexterity save against your spell save DC ({dc_formula(Ability.INTELLIGENCE)})",
                            ),
                            ("Failed", "3d10 Force damage"),
                            ("Succeeded", "Half damage"),
                        )
                    ),
                ),
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "Every Eldritch Cannon you create is now more destructive. You gain the following benefits.\n"
            "Detonate. When your cannon takes damage, you can take a Reaction to command the cannon to detonate if you are within 60 feet of it. Doing so destroys the cannon and forces each creature within 20 feet of it to make a Dexterity saving throw against your spell save DC, taking 3d10 Force damage on a failed save or half as much damage on a successful one.\n"
            "Firepower. The cannon's damage rolls and the number of Temporary Hit Points granted by Protector increase by 1d8."
        )
        return description


class FortifiedPosition(Feature):
    def __init__(self):
        super().__init__(
            name="Fortified Position",
            origin="Artillerist Artificer Level 15",
            usage_tags=["buff"],
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    (
                        "Double Firepower",
                        "Have two cannons at once and create both with the same Magic action (a spell slot for each if you pay with slots). Activate both with one Bonus Action, same option or different ones. No third cannon while you have two.",
                    ),
                    (
                        "Shimmering Field Projection",
                        "You and your allies have Half Cover while within 10 feet of your Eldritch Cannon",
                    ),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        description = (
            "You're a master at forming well-defended emplacements using your Eldritch Cannon. You gain the following benefits.\n"
            "Double Firepower. You can now have two cannons at the same time, and you can create two with the same Magic action. (If you expend a spell slot to create the first cannon, you must expend another spell slot to create the second.) You can activate both of them with the same Bonus Action, ordering them to use the same activation option or different ones. You can't create a third cannon while you have two.\n"
            "Shimmering Field Projection. You and your allies have Half Cover while within 10 feet of your Eldritch Cannon."
        )
        return description


@attr.dataclass
class ArtificerArtilleristLevel3(class_builder.SubclassLevel3):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ToolsOfTheTrade())
        data.add_feature(ArtilleristSpells())
        data.add_feature(EldritchCannon())
        data.add_spell(Spells.Shield)
        data.add_spell(Spells.Thunderwave)


@attr.dataclass
class ArtificerArtilleristLevel5(class_builder.SubclassLevel5):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(ArcaneFirearm())
        data.add_spell(Spells.ScorchingRay)
        data.add_spell(Spells.Shatter)


@attr.dataclass
class ArtificerArtilleristLevel9(class_builder.SubclassLevel9):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            ExplosiveCannon(),
            extends=EldritchCannon,
        )
        data.add_spell(Spells.Fireball)
        data.add_spell(Spells.WindWall)


@attr.dataclass
class ArtificerArtilleristLevel13(class_builder.SubclassLevel13):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.IceStorm)
        data.add_spell(Spells.WallOfFire)


@attr.dataclass
class ArtificerArtilleristLevel15(class_builder.SubclassLevel15):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_feature(
            FortifiedPosition(),
            extends=EldritchCannon,
        )


@attr.dataclass
class ArtificerArtilleristLevel17(class_builder.SubclassLevel17):
    def add_features(
        self,
        data: Grants,
    ) -> None:
        data.add_spell(Spells.ConeOfCold)
        data.add_spell(Spells.WallOfForce)


class ArtificerArtilleristCustomStarterClassArgs(ArtificerCustomStarterClassArgs):
    def __init__(
        self,
        skills: list[Skill],
    ):
        super().__init__(
            subclass=ArtificerSubclass.ARTILLERIST.value,
            skills=skills,
        )


class ArtificerArtilleristMulticlassBuilder(ArtificerMulticlassBuilder):

    def __init__(
        self,
        artificer_level_features: class_builder.BaseClassLevelFeatures,
        artificer_level: int,
        replace_spells: Optional[dict[SpellPick, SpellPick]] = None,
    ):
        super().__init__(
            artificer_level_features=artificer_level_features,
            artificer_level=artificer_level,
            subclass=ArtificerSubclass.ARTILLERIST.value,
            replace_spells=replace_spells,
        )


SUBCLASS = class_builder.SubclassEntry(
    subclass=ArtificerSubclass.ARTILLERIST,
    character_class=CharacterClass.ARTIFICER,
    args_class=ArtificerArtilleristCustomStarterClassArgs,
    levels={
        3: ArtificerArtilleristLevel3,
        5: ArtificerArtilleristLevel5,
        9: ArtificerArtilleristLevel9,
        13: ArtificerArtilleristLevel13,
        15: ArtificerArtilleristLevel15,
        17: ArtificerArtilleristLevel17,
    },
)
