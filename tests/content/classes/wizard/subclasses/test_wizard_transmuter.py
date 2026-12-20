"""Features and level builders of the subclass in
content/classes/wizard/subclasses/wizard_transmuter.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from content.spells import spell_classes as Spells
from content.classes.wizard.subclasses import wizard_transmuter
from rules.abilities import Ability
from engine.character.character import Character
from engine.character.character_sources import CharacterSources
from tests._grants import apply_level
from tests._example_builds import spell_levels


def test_transmuter_always_prepares_alter_self_at_3_and_polymorph_at_10():
    # transmuter.txt: Wondrous Alteration "You always have the Alter Self spell
    # prepared" (3); Shape-Shifter "You always have the Polymorph spell prepared" (10).
    sources = CharacterSources(spell_casting_ability=Ability.INTELLIGENCE)
    apply_level(
        wizard_transmuter.WizardTransmuterLevel3(
            Spells.Catapult,
            Spells.BlindnessDeafness,
        ),
        sources,
    )
    assert spell_levels(Character(sources)) == {
        "Alter Self": 3,
        "Catapult": 3,
        "Blindness/Deafness": 3,
    }
    apply_level(wizard_transmuter.WizardTransmuterLevel10(), sources)
    assert spell_levels(Character(sources))["Polymorph"] == 10
