"""Features and level builders of the subclass in
content/classes/wizard/subclasses/wizard_necromancer.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.abilities import Ability
from rules.damage import DamageType
from tests._grants import apply_level
from engine.character.character_sources import CharacterSources
from content.spells import spell_classes as Spells
from content.classes.wizard.subclasses import wizard_necromancer
from builds.examples.y2024_wizard_necromancy_mordecai_ashgrave import (
    Y2024WizardNecromancyMordecaiAshgraveCharacterBuilder,
)
from tests._example_builds import build_example, spell_levels


class TestArcanaUnleashedSubclasses:
    """Subclasses from Arcana Unleashed (SourceTexts/SubclassTexts2024/)."""

    def test_necromancy_spellbook_grants_necrotic_resistance(self, make_sources):
        # necromancer.txt: "Necrotic Resistance. You have Resistance to
        # Necrotic damage."
        from content.classes.wizard.subclasses import wizard_necromancer

        sources = make_sources()
        sources.add_effect(wizard_necromancer.NecromancySpellbook())
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.NECROTIC)
        assert not character.is_resistant_to_damage(DamageType.RADIANT)


NECROMANCER = Y2024WizardNecromancyMordecaiAshgraveCharacterBuilder


def test_necromancer_adds_find_familiar_at_3_and_animate_dead_at_6():
    # necromancer.txt: "Undead Familiar. The Find Familiar spell appears in your
    # spellbook" (Level 3); Undead Thralls: "You always have Animate Dead
    # prepared" (Level 6).
    sources = CharacterSources(spell_casting_ability=Ability.INTELLIGENCE)
    apply_level(
        wizard_necromancer.WizardNecromancerLevel3(
            Spells.CauseFear,
            Spells.RayOfEnfeeblement,
        ),
        sources,
    )
    levels = spell_levels(Character(sources))
    assert levels == {"Cause Fear": 3, "Ray of Enfeeblement": 3, "Find Familiar": 3}
    apply_level(wizard_necromancer.WizardNecromancerLevel6(), sources)
    assert spell_levels(Character(sources))["Animate Dead"] == 6


def test_necrotic_resistance_arrives_with_the_spellbook_not_before():
    for level, resistant in ((2, False), (3, True), (20, True)):
        character = build_example(NECROMANCER, level)
        assert character.is_resistant_to_damage(DamageType.NECROTIC) is resistant, level


def test_necrotic_resistance_is_only_necrotic():
    character = build_example(NECROMANCER)
    for damage_type in DamageType:
        if damage_type is DamageType.NECROTIC:
            continue
        assert not character.is_resistant_to_damage(damage_type), damage_type
