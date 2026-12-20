"""Features and level builders of the subclass in
content/classes/wizard/subclasses/wizard_conjurer.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from content.spells import spell_classes as Spells
from content.classes.wizard.subclasses import wizard_conjurer
from rules.abilities import Ability
from engine.character.character import Character
from engine.character.character_sources import CharacterSources
from tests._grants import apply_level
from tests._example_builds import spell_levels


def test_conjurer_savant_grants_two_then_one_per_tier():
    sources = CharacterSources(spell_casting_ability=Ability.INTELLIGENCE)
    apply_level(
        wizard_conjurer.WizardConjurerLevel3(
            Spells.Grease,
            Spells.CloudOfDaggers,
        ),
        sources,
    )
    assert spell_levels(Character(sources)) == {"Grease": 3, "Cloud of Daggers": 3}
    apply_level(
        wizard_conjurer.WizardConjurerLevel5(Spells.SummonFey),
        sources,
    )
    apply_level(wizard_conjurer.WizardConjurerLevel17(Spells.Gate), sources)
    assert spell_levels(Character(sources)) == {
        "Grease": 3,
        "Cloud of Daggers": 3,
        "Summon Fey": 5,
        "Gate": 17,
    }


def test_savant_rejects_spells_that_are_not_on_the_wizard_list():
    # conjurer.txt: "Wizard spells from the Conjuration school" (DI-140).
    with pytest.raises(ValueError):
        wizard_conjurer.WizardConjurerLevel3(
            Spells.Goodberry,
            Spells.CloudOfDaggers,
        )
