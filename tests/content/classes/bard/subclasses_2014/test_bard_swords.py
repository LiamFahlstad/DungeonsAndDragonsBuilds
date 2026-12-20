"""Features and level builders of the 2014 subclass in
content/classes/bard/subclasses_2014/bard_swords.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

from tests._grants import apply_level
from engine.character.character import Character
from engine.character.class_levels import ClassLevels
from content.classes.bard.subclasses_2014.bard_swords import BardSwordsLevel3
from content.feats import fighting_styles
from content.items.weapons import martial_melee
from rules.armor import ArmorType
from rules.classes import CharacterClass
from engine.character.character_sources import CharacterSources
from tests._grants import granted


class TestPromisedProficienciesGranted:
    def test_college_of_swords_bonus_proficiencies(self, make_character):
        # "...you gain proficiency with medium armor and the scimitar."
        sources = CharacterSources(
            class_levels=ClassLevels(level_per_class={CharacterClass.BARD: 3})
        )
        apply_level(BardSwordsLevel3(fighting_style=fighting_styles.Dueling()), sources)
        data = Character(sources)
        character = granted(data, make_character)
        assert ArmorType.MEDIUM in character.armor_training()
        assert martial_melee.Scimitar().is_proficient(character)
        assert not martial_melee.Longsword().is_proficient(character)
