"""Features and level builders of the subclass in
content/classes/sorcerer/subclasses/sorcerer_draconic.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from engine.character.character import Character
from engine.character.grants import Grants
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.damage import DamageType
from run_character_creator import BuildSelector
from content.classes.sorcerer.subclasses import sorcerer_draconic
from engine.character.character_sources import CharacterSources
from tests._grants import names_and_levels


class TestSorcererAndWarlockSpellGrantLevels:
    def test_draconic_sorcery_spell_names_and_levels(self):
        # SourceTexts/SubclassTexts2024/draconic_sorcery.txt - Draconic Spells
        # table: 3 Alter Self/Chromatic Orb/Command/Dragon's Breath (4 spells,
        # not the usual 2 - Sorcerer subclasses start at level 3 too),
        # 5 Fear/Fly, 7 Arcane Eye/Charm Monster, 9 Legend Lore/Summon Dragon.
        #
        # Constructed directly from the builder module (rather than via a real
        # Y2024 example build) because the only level-5+ Draconic example in
        # BuildSelector (Y2024_Sorcerer_Draconic_IgnatiaEmberscale) never
        # registers SorcererDraconicLevel5 in its level map even though the
        # character is Sorcerer level 5 - see bug note in the test report.
        from content.classes.sorcerer.subclasses import sorcerer_draconic

        sources = CharacterSources(spell_casting_ability=Ability.CHARISMA)
        # A Grants scope is what ClassBuilder.create() hands each level's
        # add_features(): it stamps every spell with that level.
        sorcerer_draconic.SorcererDraconicLevel3().add_features(
            Grants(sources, 3, "Sorcerer")
        )
        sorcerer_draconic.SorcererDraconicLevel5().add_features(
            Grants(sources, 5, "Sorcerer")
        )
        data = Character(sources)

        by_level = {}
        for spell, level in names_and_levels(data):
            by_level.setdefault(level, set()).add(spell)
        assert by_level[3] == {
            "Alter Self",
            "Chromatic Orb",
            "Command",
            "Dragon's Breath",
        }
        assert by_level[5] == {"Fear", "Fly"}

    def test_archfey_patron_never_grants_spells_past_level_9(self):
        # SourceTexts/SubclassTexts2024/archfey_patron.txt - Archfey Spells table
        # stops at Warlock level 9 (Dominate Person, Seeming); unlike Paladin
        # oaths there is no 13th/17th-level row for Warlock patrons.
        data = BuildSelector.get_build("Y2024_Warlock_Archfey_CaelumBladefey").build()
        grant_levels = {s.grant_level for s in data.spells}
        for forbidden_level in (13, 17):
            assert forbidden_level not in grant_levels

    def test_archfey_patron_level_3_spell_names(self):
        # SourceTexts/SubclassTexts2024/archfey_patron.txt - level 3 row:
        # Calm Emotions, Faerie Fire, Misty Step, Phantasmal Force, Sleep (5).
        data = BuildSelector.get_build("Y2024_Warlock_Archfey_WrennaThornpact").build()
        level_3_spells = {
            spell for spell, level in names_and_levels(data) if level == 3
        }
        # Subset: cantrips/level-1 spells known also tag as grant level 3 for
        # a level-3 Warlock, alongside the always-prepared Archfey Spells.
        assert {
            "Calm Emotions",
            "Faerie Fire",
            "Misty Step",
            "Phantasmal Force",
            "Sleep",
        } <= level_3_spells


class TestSorcererDraconicResilienceAndElementalAffinity:
    def test_draconic_resilience_hp_bonus_scales_with_sorcerer_level(
        self, make_sources
    ):
        # SourceTexts/SubclassTexts2024/draconic_sorcery.txt: "Your Hit Point
        # maximum increases by 3, and it increases by 1 whenever you gain
        # another Sorcerer level." At Sorcerer level L (L >= 3) that is
        # 3 + (L - 3) extra hit points.
        for sorcerer_level, expected_bonus in (
            (3, 3 + (3 - 3)),
            (6, 3 + (6 - 3)),
            (12, 3 + (12 - 3)),
        ):
            sources = make_sources(levels={CharacterClass.SORCERER: sorcerer_level})
            without = Character(sources)
            sources.add_effect(sorcerer_draconic.DraconicResilience())
            character = Character(sources)
            bonus = character.calculate_hit_points() - without.calculate_hit_points()
            assert bonus == expected_bonus

    def test_draconic_resilience_ac_unarmored_formula(self, make_sources):
        # "While you aren't wearing armor, your base Armor Class equals 10
        # plus your Dexterity and Charisma modifiers." DEX 14 (+2), CHA 16 (+3).
        sources = make_sources(
            dexterity=14, charisma=16, levels={CharacterClass.SORCERER: 3}
        )
        sources.add_effect(sorcerer_draconic.DraconicResilience())
        character = Character(sources)
        assert character.calculate_armor_class() == 10 + 2 + 3

    def test_elemental_affinity_grants_a_resistance(self, make_sources):
        sources = make_sources(levels={CharacterClass.SORCERER: 6}, charisma=16)
        sources.add_effect(sorcerer_draconic.ElementalAffinity(DamageType.COLD))
        character = Character(sources)
        assert character.is_resistant_to_damage(DamageType.COLD)
        assert not character.is_resistant_to_damage(DamageType.FIRE)

    def test_elemental_affinity_rejects_non_draconic_type(self):
        # Only Acid, Cold, Fire, Lightning, or Poison may be chosen.
        with pytest.raises(ValueError):
            sorcerer_draconic.ElementalAffinity(DamageType.RADIANT)
