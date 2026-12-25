"""A spell the player picks (chosen=True) that another grant already gives is
a wasted pick, and validate() rejects it. Two fixed grants of one spell are
fine: the 2024 Druid's Druidic always prepares Speak with Animals, and a
domain, oath or circle table may give a spell the character already has.
"""

import pytest

from content.classes.druid import druid_features
from content.feats import origin_feats
from content.spells import spell_classes as Spells
from engine.character.character import Character
from engine.character.character_sources import CharacterSources
from engine.character.grants import Grants
from engine.records.grant_stamp import GrantKind
from rules.abilities import Ability

WIS = Ability.WISDOM


@pytest.fixture
def sources(make_sources) -> CharacterSources:
    sources = make_sources(wisdom=16)
    sources.spell_casting_ability = WIS
    return sources


def _magic_initiate_druid_with(spell, sources: CharacterSources) -> None:
    feat = origin_feats.MagicInitiateDruid(
        Spells.Druidcraft, Spells.Guidance, spell, WIS
    )
    feat.grant_to(Grants(sources, 1, "Sage", GrantKind.BACKGROUND))


class TestWastedPicks:
    def test_a_feat_pick_and_a_class_pick_of_one_spell_fail(self, sources):
        # The Ranger build: Magic Initiate (Druid) and the Ranger level 3
        # prepared spell both pick Speak with Animals.
        _magic_initiate_druid_with(Spells.SpeakWithAnimals, sources)
        Grants(sources, 3, "Ranger").add_spell(Spells.SpeakWithAnimals, chosen=True)
        with pytest.raises(ValueError, match="Speak with Animals"):
            Character(sources).validate()

    def test_a_pick_of_a_spell_a_feature_always_prepares_fails(self, sources):
        # Druidic always prepares Speak with Animals, so picking it again with
        # Magic Initiate (Druid) gains nothing.
        Grants(sources, 1, "Druid").add_feature(druid_features.Druidic())
        _magic_initiate_druid_with(Spells.SpeakWithAnimals, sources)
        with pytest.raises(ValueError, match="Speak with Animals"):
            Character(sources).validate()

    def test_a_class_pick_of_a_subclass_table_spell_fails(self, sources):
        Grants(sources, 3, "Life Domain", GrantKind.SUBCLASS).add_spell(Spells.Bless)
        Grants(sources, 3, "Cleric").add_spell(Spells.Bless, chosen=True)
        with pytest.raises(ValueError, match="Bless"):
            Character(sources).validate()

    def test_the_error_names_the_spell_and_both_grants(self, sources):
        Grants(sources, 1, "Ranger").add_spell(Spells.CureWounds, chosen=True)
        Grants(sources, 3, "Fey Touched").add_spell(Spells.CureWounds)
        with pytest.raises(ValueError) as error:
            Character(sources).validate()
        message = str(error.value)
        assert "Cure Wounds" in message
        assert "Ranger level 1" in message
        assert "Fey Touched level 3" in message


class TestAllowed:
    def test_two_fixed_grants_of_one_spell_pass(self, sources):
        # Druidic and a Circle of the Land table may both give a spell.
        Grants(sources, 1, "Druid").add_feature(druid_features.Druidic())
        Grants(sources, 3, "Circle of the Land", GrantKind.SUBCLASS).add_spell(
            Spells.SpeakWithAnimals
        )
        character = Character(sources).validate()
        assert [spell.name for spell in character.spells].count(
            "Speak with Animals"
        ) == 2

    def test_distinct_picks_pass(self, sources):
        _magic_initiate_druid_with(Spells.SpeakWithAnimals, sources)
        Grants(sources, 3, "Ranger").add_spell(Spells.FogCloud, chosen=True)
        character = Character(sources).validate()
        assert {"Speak with Animals", "Fog Cloud"} <= {
            spell.name for spell in character.spells
        }


class TestReplacements:
    def test_a_pick_replaced_into_a_spell_already_granted_fails(self, sources):
        Grants(sources, 1, "Ranger").add_spell(Spells.Longstrider, chosen=True)
        Grants(sources, 1, "Druid").add_feature(druid_features.Druidic())
        sources.replace_spell(Spells.Longstrider, Spells.SpeakWithAnimals)
        with pytest.raises(ValueError, match="Speak with Animals"):
            Character(sources).validate()


class TestSheetLabel:
    @pytest.mark.parametrize(
        ("source", "chosen", "label"),
        [
            (None, True, "Chosen spell"),
            ("Star Map", True, "Star Map"),
            ("Star Map", False, "Star Map"),
            (None, False, None),
        ],
    )
    def test_a_pick_without_a_label_shows_as_chosen(
        self, sources, source, chosen, label
    ):
        Grants(sources, 1, "Wizard").add_spell(
            Spells.Shield, source=source, chosen=chosen
        )
        (spell,) = Character(sources).spells
        assert spell.source == label
