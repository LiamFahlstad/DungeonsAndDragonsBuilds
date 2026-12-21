"""Features and level builders of the subclass in
content/classes/cleric/subclasses/cleric_arcana.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from engine.character.character import Character
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from content.classes.cleric.subclasses import cleric_arcana
from tests._grants import apply_level, cleric_with_channel_divinity
from engine.character.character_sources import CharacterSources
from content.spells import spell_classes as Spells, lists
from builds.examples.y2024_cleric_arcana_maelis_runeward import (
    Y2024ClericArcanaMaelisRunewardCharacterBuilder,
)
from tests._example_builds import build_example, spell_levels
from tests._grants import names_and_levels


class TestArcanaUnleashedSubclasses:
    """Subclasses from Arcana Unleashed (SourceTexts/SubclassTexts2024/)."""

    def test_arcana_domain_spells_by_cleric_level(self):
        # arcana_domain.txt - Arcana Domain Spells table:
        # 3: Detect Magic, Magic Missile, Magic Weapon, Nystul's Magic Aura
        # 5: Counterspell, Dispel Magic
        # 7: Arcane Eye, Leomund's Secret Chest
        # 9: Bigby's Hand, Teleportation Circle
        from content.classes.cleric.subclasses import cleric_arcana

        sources = cleric_with_channel_divinity()
        apply_level(
            cleric_arcana.ClericArcanaLevel3(
                Skill.ARCANA, Spells.FireBolt, Spells.MageHand
            ),
            sources,
        )
        for level in (
            cleric_arcana.ClericArcanaLevel5(),
            cleric_arcana.ClericArcanaLevel7(),
            cleric_arcana.ClericArcanaLevel9(),
        ):
            apply_level(level, sources)
        assert sorted(names_and_levels(Character(sources))) == sorted(
            [
                ("Detect Magic", 3),
                ("Magic Missile", 3),
                ("Magic Weapon", 3),
                ("Nystul's Magic Aura", 3),
                # Student of Arcana: "You learn two Wizard cantrips of your choice."
                ("Fire Bolt", 3),
                ("Mage Hand", 3),
                ("Counterspell", 5),
                ("Dispel Magic", 5),
                ("Arcane Eye", 7),
                ("Leomund's Secret Chest", 7),
                ("Bigby's Hand", 9),
                ("Teleportation Circle", 9),
            ]
        )

    def test_student_of_arcana_grants_arcana_or_a_cleric_skill(self, make_sources):

        sources = make_sources()
        sources.add_effect(
            cleric_arcana.StudentOfArcana(
                Skill.ARCANA, Spells.FireBolt, Spells.MageHand
            )
        )
        assert Character(sources).is_proficient_in_skill(Skill.ARCANA)
        sources = make_sources()
        sources.add_effect(
            cleric_arcana.StudentOfArcana(
                Skill.MEDICINE, Spells.FireBolt, Spells.MageHand
            )
        )
        assert Character(sources).is_proficient_in_skill(Skill.MEDICINE)
        # Stealth isn't one of the Cleric's level 1 skills.
        with pytest.raises(ValueError):
            cleric_arcana.StudentOfArcana(
                Skill.STEALTH, Spells.FireBolt, Spells.MageHand
            )


# The example build of this subclass.
CLERIC = Y2024ClericArcanaMaelisRunewardCharacterBuilder


def test_arcana_domain_spells_are_not_granted_early():
    # arcana_domain.txt table: each tier arrives only at its own Cleric level.
    sources = cleric_with_channel_divinity()
    apply_level(
        cleric_arcana.ClericArcanaLevel3(
            Skill.ARCANA,
            Spells.FireBolt,
            Spells.MageHand,
        ),
        sources,
    )
    assert {s.name for s in Character(sources).spells} == {
        "Detect Magic",
        "Magic Missile",
        "Magic Weapon",
        "Nystul's Magic Aura",
        "Fire Bolt",
        "Mage Hand",
    }
    apply_level(cleric_arcana.ClericArcanaLevel5(), sources)
    levels = spell_levels(Character(sources))
    assert levels["Counterspell"] == levels["Dispel Magic"] == 5
    assert "Arcane Eye" not in levels and "Bigby's Hand" not in levels


def test_arcana_domain_cantrips_are_wizard_cantrips_chosen_not_prepared(make_sources):
    # "You learn two Wizard cantrips of your choice." Nothing else at level 3
    # besides the four prepared domain spells; the skill is the one chosen.
    from content.classes.cleric import cleric_features
    from tests._grants import grant

    sources = make_sources(levels={CharacterClass.CLERIC: 3}, wisdom=14)
    sources.spell_casting_ability = Ability.WISDOM
    grant(sources).add_feature(cleric_features.ChannelDivinity())
    apply_level(
        cleric_arcana.ClericArcanaLevel3(
            Skill.HISTORY,
            Spells.FireBolt,
            Spells.MageHand,
        ),
        sources,
    )
    character = Character(sources).validate()
    assert character.is_proficient_in_skill(Skill.HISTORY)
    assert not character.is_proficient_in_skill(Skill.ARCANA)
    assert len(character.spells) == 4 + 2
    assert [f.name for f in character.iter_features_with_extensions()] == [
        "Channel Divinity",
        "Modify Magic",
        "Student of Arcana",
    ]


def test_magical_mastery_adds_one_wizard_spell_each_of_levels_6_to_9():
    # arcana_domain.txt Level 17: "four Wizard spells, one from each of levels
    # 6, 7, 8, and 9. You thereafter always have those spells prepared."
    sources = CharacterSources(spell_casting_ability=Ability.WISDOM)
    apply_level(
        cleric_arcana.ClericArcanaLevel17(
            Spells.Disintegrate,
            Spells.Teleport,
            Spells.MindBlank,
            Spells.TimeStop,
        ),
        sources,
    )
    character = Character(sources)
    assert spell_levels(character) == {
        "Disintegrate": 17,
        "Teleport": 17,
        "Mind Blank": 17,
        "Time Stop": 17,
    }
    assert [f.name for f in character.features] == ["Magical Mastery"]


def test_student_of_arcana_pool_is_arcana_plus_cleric_level_1_skills():
    # Cleric level-1 list (2024 PHB): History, Insight, Medicine, Persuasion, Religion.
    for skill in (
        Skill.ARCANA,
        Skill.HISTORY,
        Skill.INSIGHT,
        Skill.MEDICINE,
        Skill.PERSUASION,
        Skill.RELIGION,
    ):
        cleric_arcana.StudentOfArcana(skill, Spells.FireBolt, Spells.MageHand)
    for skill in (Skill.NATURE, Skill.ATHLETICS, Skill.STEALTH):
        with pytest.raises(ValueError):
            cleric_arcana.StudentOfArcana(skill, Spells.FireBolt, Spells.MageHand)


def test_cleric_magical_mastery_example_adds_one_wizard_spell_per_level_6_to_9():
    # arcana_domain.txt Level 17: "four Wizard spells, one from each of levels 6, 7, 8, and 9".
    before = {s.name for s in build_example(CLERIC, 16).spells}
    wizard_by_level = {
        n: {spell.rules.name for spell in lists.WIZARD[n]} for n in (6, 7, 8, 9)
    }
    new = [s.name for s in build_example(CLERIC, 17).spells if s.name not in before]
    found = {
        n: [name for name in new if name in wizard_by_level[n]] for n in (6, 7, 8, 9)
    }
    # (A Cleric also prepares one level-9 spell of its own at 17, e.g. Gate,
    # which is on the Wizard list too - so level 9 may show two.)
    assert [len(found[n]) for n in (6, 7, 8)] == [1, 1, 1]
    assert len(found[9]) in (1, 2)
