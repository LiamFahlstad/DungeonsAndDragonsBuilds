"""Features and level builders of the subclass in
content/classes/cleric/subclasses/cleric_life.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from tests._grants import apply_level, cleric_with_channel_divinity


class TestClericDomainSpellLevels:
    def test_life_domain_spell_count_by_level(self):
        # SourceTexts/SubclassTexts2024/life_domain.txt - Life Domain Spells table:
        # 3: Aid, Bless, Cure Wounds, Lesser Restoration (4)
        # 5: Mass Healing Word, Revivify (2)
        # 7: Aura of Life, Death Ward (2)
        # 9: Greater Restoration, Mass Cure Wounds (2)
        # (no 13/17 tier for Life Domain)
        from content.classes.cleric.subclasses import cleric_life

        sources = cleric_with_channel_divinity()
        apply_level(cleric_life.ClericLifeLevel3(), sources)
        assert len(Character(sources).spells) == 4
        apply_level(cleric_life.ClericLifeLevel5(), sources)
        assert len(Character(sources).spells) == 4 + 2
        apply_level(cleric_life.ClericLifeLevel7(), sources)
        assert len(Character(sources).spells) == 4 + 2 + 2
        apply_level(cleric_life.ClericLifeLevel9(), sources)
        assert len(Character(sources).spells) == 4 + 2 + 2 + 2
