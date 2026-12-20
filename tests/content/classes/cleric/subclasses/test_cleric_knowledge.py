"""Features and level builders of the subclass in
content/classes/cleric/subclasses/cleric_knowledge.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from engine.character.character import Character
from rules.abilities import Ability, Skill
from content.classes.cleric.subclasses import cleric_knowledge
from engine.features.improvements import SavingThrowProficiency
from tests._grants import apply_level, cleric_with_channel_divinity


class TestClericDomainSpellLevels:
    def test_knowledge_domain_spell_count_at_level_3_is_six(self):
        # SourceTexts/SubclassTexts2024/knowledge_domain.txt - Knowledge Domain
        # Spells table, Cleric level 3 row lists SIX prepared spells (Command,
        # Comprehend Languages, Detect Magic, Detect Thoughts, Identify, Mind
        # Spike) - twice as many as most other domains' level-3 row.
        from content.classes.cleric.subclasses import cleric_knowledge

        sources = cleric_with_channel_divinity()
        apply_level(
            cleric_knowledge.ClericKnowledgeLevel3(Skill.ARCANA, Skill.HISTORY), sources
        )
        assert len(Character(sources).spells) == 6


class TestSkillAndSavingThrowGrants:
    def test_knowledge_domain_blessings_grants_proficiency_and_expertise(
        self, make_sources
    ):
        # SourceTexts/SubclassTexts2024/knowledge_domain.txt, Cleric level 3:
        # "...in two of the following skills of your choice: Arcana, History,
        # Nature, or Religion. You have Expertise in those two skills."
        sources = make_sources()
        sources.add_effect(
            cleric_knowledge.BlessingsOfKnowledge(Skill.ARCANA, Skill.RELIGION)
        )
        character = Character(sources)
        assert character.is_proficient_in_skill(Skill.ARCANA)
        assert character.is_proficient_in_skill(Skill.RELIGION)
        assert character.has_expertise_in_skill(Skill.ARCANA)
        assert character.has_expertise_in_skill(Skill.RELIGION)
        assert not character.has_expertise_in_skill(Skill.HISTORY)

    def test_knowledge_domain_blessings_rejects_skill_outside_the_pool(self):
        # Only Arcana, History, Nature, or Religion are allowed choices.
        with pytest.raises(ValueError):
            cleric_knowledge.BlessingsOfKnowledge(Skill.ARCANA, Skill.STEALTH)

    def test_unfettered_mind_grants_intelligence_save_first(self, make_sources):
        # SourceTexts/SubclassTexts2024/knowledge_domain.txt, Cleric level 6:
        # "you gain proficiency in Intelligence saving throws."
        sources = make_sources()
        sources.add_effect(cleric_knowledge.UnfetteredMind())
        character = Character(sources)
        assert character.is_proficient_in_saving_throw(Ability.INTELLIGENCE)

    def test_unfettered_mind_falls_back_when_int_already_proficient(self, make_sources):
        # "If you already have this proficiency, you instead gain saving
        # throw proficiency with one ability in which you lack it."
        sources = make_sources()
        sources.add_effect(SavingThrowProficiency([Ability.INTELLIGENCE]))
        sources.add_effect(cleric_knowledge.UnfetteredMind())
        # STRENGTH is first in the fallback list after INTELLIGENCE.
        character = Character(sources)
        assert character.is_proficient_in_saving_throw(Ability.STRENGTH)
