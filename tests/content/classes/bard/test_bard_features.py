"""content/classes/bard/bard_features.py: the Bard's class features.

Expected values come from the 2024 PHB class table and feature text,
never from the engine's own output."""

from content.classes.bard import bard_features
from engine.features.improvements import SkillProficiency
from rules.abilities import Skill
from rules.classes import CharacterClass
from engine.character.character import Character
from tests._grants import apply_features


class TestOtherFeatures:
    def test_jack_of_all_trades_half_pb_rounded_down(self, make_sources):
        sources = make_sources(levels={CharacterClass.BARD: 5})  # PB 3
        sources.add_effect(SkillProficiency([Skill.PERFORMANCE]))
        character = Character(sources)
        character = apply_features(character, [bard_features.JackOfAllTrades()])
        assert character.get_skill_modifier(Skill.ARCANA) == 1
        assert character.get_skill_modifier(Skill.PERFORMANCE) == 3
