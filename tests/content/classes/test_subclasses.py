"""2024 subclasses checked together, where one table covers several
(content/classes/<class>/subclasses/). One subclass's own tests are in
tests/content/classes/<class>/subclasses/test_<module>.py.

Expected values are transcribed from SourceTexts/SubclassTexts2024/<subclass>.txt
(quoted in comments next to each assertion), never read off the engine's output."""

import pytest
from rules.classes import CharacterClass
from run_character_creator import BuildSelector
from content.classes.warlock.subclasses import warlock_archfey, warlock_fiend
from tests._grants import names_and_levels


class TestPaladinOathSpellGrantLevels:
    def test_oath_of_devotion_full_table_via_real_build(self):
        # SourceTexts/SubclassTexts2024/oath_of_devotion.txt - Oath of Devotion
        # Spells table: 3, 5, 9, 13, 17 (five tiers, two spells each = 10 total).
        data = BuildSelector.get_build("Y2024_Paladin_Devotion_ElricPactsworn").build()
        assert data.level_per_class[CharacterClass.PALADIN] >= 17
        oath_spells = {
            "Protection from Evil and Good",
            "Shield of Faith",
            "Aid",
            "Zone of Truth",
            "Beacon of Hope",
            "Dispel Magic",
            "Freedom of Movement",
            "Guardian of Faith",
            "Commune",
            "Flame Strike",
        }
        oath_grant_levels = {
            level
            for spell, level in names_and_levels(data)
            if getattr(spell, "value", spell) in oath_spells
        }
        assert oath_grant_levels == {3, 5, 9, 13, 17}

    def test_oath_of_glory_spell_names_and_levels(self):
        # SourceTexts/SubclassTexts2024/oath_of_glory.txt - Oath of Glory Spells
        # table: 3 Guiding Bolt/Heroism, 5 Enhance Ability/Magic Weapon,
        # 9 Haste/Protection from Energy, 13 Compulsion/Freedom of Movement,
        # 17 Legend Lore/Yolande's Regal Presence. Note: no row at 7th level.
        data = BuildSelector.get_build("Y2024_Paladin_Glory_BalderSunoath").build()
        assert data.level_per_class[CharacterClass.PALADIN] == 20
        by_level = {}
        for spell, level in names_and_levels(data):
            by_level.setdefault(level, set()).add(spell)
        # Subset checks (not equality): the level tag is also shared by
        # non-subclass spells granted at the same character level (e.g. feats
        # or class spells known), so extra entries at a level don't indicate
        # a problem here - only missing/misplaced Oath of Glory spells do.
        assert {"Guiding Bolt", "Heroism"} <= by_level[3]
        assert {"Enhance Ability", "Magic Weapon"} <= by_level.get(5, set())
        assert {"Haste", "Protection from Energy"} <= by_level.get(9, set())
        assert {"Compulsion", "Freedom of Movement"} <= by_level.get(13, set())
        assert {"Legend Lore", "Yolande's Regal Presence"} <= by_level.get(17, set())
        # None of the Oath of Glory spells themselves show up at 7 (the table
        # has no row there) - other level-7 entries are unrelated class spells.
        oath_of_glory_spells = {
            "Guiding Bolt",
            "Heroism",
            "Enhance Ability",
            "Magic Weapon",
            "Haste",
            "Protection from Energy",
            "Compulsion",
            "Freedom of Movement",
            "Legend Lore",
            "Yolande's Regal Presence",
        }
        assert not (oath_of_glory_spells & by_level.get(7, set()))


# ---------------------------------------------------------------------------
# Resource counts (number_of_uses) that scale with an ability modifier.
# ---------------------------------------------------------------------------


class TestChaModifierResourceCounts:
    @pytest.mark.parametrize(
        "feature_cls",
        [
            warlock_archfey.StepsOfTheFey,
            warlock_fiend.DarkOnesOwnLuck,
        ],
        ids=["StepsOfTheFey", "DarkOnesOwnLuck"],
    )
    @pytest.mark.parametrize(
        "charisma,expected_uses",
        [(8, 1), (10, 1), (16, 3), (18, 4)],
        ids=["cha8_min1", "cha10_min1", "cha16", "cha18"],
    )
    def test_uses_equal_charisma_modifier_minimum_one(
        self, make_character, feature_cls, charisma, expected_uses
    ):
        # Both features read: "a number of times equal to your Charisma
        # modifier (minimum of once)". CHA 8/10 -> mod 0/-1 (still 1 use), 16
        # -> mod 3, 18 -> mod 4.
        character = make_character(charisma=charisma)
        assert feature_cls().number_of_uses(character) == expected_uses
