"""Features and level builders of the subclass in
content/classes/druid/subclasses/druid_land.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from rules.dice import Dice
from engine.character.character import Character
from rules.abilities import Ability
from rules.classes import CharacterClass, DruidLandType
from content.classes.druid.subclasses import druid_land
from tests._grants import apply_level
from engine.character.character_sources import CharacterSources


class TestDruidCircleOfTheLandSpells:
    # SourceTexts/SubclassTexts2024/circle_of_the_land.txt - Circle Spells
    # tables, one per land type, keyed by Druid level.
    LAND_SPELLS = {
        DruidLandType.ARID: {
            3: {"Blur", "Burning Hands", "Fire Bolt"},
            5: {"Fireball"},
            7: {"Blight"},
            9: {"Wall of Stone"},
        },
        DruidLandType.POLAR: {
            3: {"Fog Cloud", "Hold Person", "Ray of Frost"},
            5: {"Sleet Storm"},
            7: {"Ice Storm"},
            9: {"Cone of Cold"},
        },
        DruidLandType.TEMPERATE: {
            3: {"Misty Step", "Shocking Grasp", "Sleep"},
            5: {"Lightning Bolt"},
            7: {"Freedom of Movement"},
            9: {"Tree Stride"},
        },
        DruidLandType.TROPICAL: {
            3: {"Acid Splash", "Ray of Sickness", "Web"},
            5: {"Stinking Cloud"},
            7: {"Polymorph"},
            9: {"Insect Plague"},
        },
    }

    LEVEL_BUILDERS = {
        3: druid_land.DruidLandLevel3,
        5: druid_land.DruidLandLevel5,
        7: druid_land.DruidLandLevel7,
        9: druid_land.DruidLandLevel9,
    }

    @pytest.mark.parametrize("land_type", list(DruidLandType))
    @pytest.mark.parametrize("level", [3, 5, 7, 9])
    def test_land_spells_by_type_and_level(self, land_type, level):
        sources = CharacterSources(spell_casting_ability=Ability.WISDOM)
        builder_cls = self.LEVEL_BUILDERS[level]
        apply_level(builder_cls(land_type=land_type), sources)
        data = Character(sources)
        names = {s.name for s in data.spells}
        assert names == self.LAND_SPELLS[land_type][level]


class TestDruidLandsAidDamageDiceScaling:
    # SourceTexts/SubclassTexts2024/circle_of_the_land.txt, Land's Aid:
    # "taking 2d6 Necrotic damage... The damage and healing increase by 1d6
    # when you reach Druid levels 10 (3d6) and 14 (4d6)."
    @pytest.mark.parametrize(
        "druid_level,expected_dice",
        [(3, "2d6"), (9, "2d6"), (10, "3d6"), (13, "3d6"), (14, "4d6"), (20, "4d6")],
    )
    def test_lands_aid_dice_by_druid_level(
        self, make_character, druid_level, expected_dice
    ):
        character = make_character(levels={CharacterClass.DRUID: druid_level})
        assert druid_land.LANDS_AID_DICE.at(character) == Dice.parse(expected_dice)
