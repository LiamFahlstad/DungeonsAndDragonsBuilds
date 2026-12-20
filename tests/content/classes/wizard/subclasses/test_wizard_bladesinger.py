"""Features and level builders of the subclass in
content/classes/wizard/subclasses/wizard_bladesinger.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

import pytest
from run_character_creator import BuildSelector
from rules.weapons import WeaponProficiency


class TestBladesingerTrainingInWarAndSongWeaponProficiency:
    def test_training_in_war_and_song_grants_martial_weapon_proficiency(self):
        data = BuildSelector.get_build(
            "Y2024_Wizard_Bladesinger_IlyanaBladesong"
        ).build()
        from engine.items.weapon import is_proficient_with
        from content.items.weapons.martial_melee import Scimitar

        # Scimitar: Martial Melee, Finesse + Light (no Two-Handed/Heavy), so a
        # Bladesinger with Training in War and Song should be proficient.
        character = data.validate()
        assert is_proficient_with(Scimitar(), character.weapon_proficiencies())


class TestBladesingerWeaponProficiencyScope:
    # "proficiency with all Melee Martial weapons that don't have the
    # Two-Handed or Heavy property"
    @pytest.mark.parametrize(
        "weapon_name, expected",
        [
            ("Scimitar", True),  # Finesse, Light
            ("Longsword", True),  # Versatile only
            ("Rapier", True),  # Finesse
            ("Greatsword", False),  # Heavy, Two-Handed
            ("Glaive", False),  # Heavy, Two-Handed, Reach
        ],
    )
    def test_martial_melee_not_heavy_or_two_handed(self, weapon_name, expected):
        from content.items.weapons import martial_melee
        from engine.items.weapon import weapon_matches_proficiency
        from rules.weapons import WeaponProficiency

        weapon = getattr(martial_melee, weapon_name)()
        assert (
            weapon_matches_proficiency(
                weapon, WeaponProficiency.MARTIAL_MELEE_NOT_HEAVY_OR_TWO_HANDED
            )
            == expected
        )

    def test_does_not_cover_martial_ranged(self):
        from content.items.weapons import ranged
        from engine.items.weapon import weapon_matches_proficiency
        from rules.weapons import WeaponProficiency

        # Hand Crossbow is Light, but ranged - not a Melee Martial weapon.
        assert not weapon_matches_proficiency(
            ranged.HandCrossbow().traits,
            WeaponProficiency.MARTIAL_MELEE_NOT_HEAVY_OR_TWO_HANDED,
        )
