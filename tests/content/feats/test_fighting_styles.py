"""Fighting styles (content/feats/fighting_styles.py),
checked against the 2024 PHB wording."""

import pytest
from content.feats import fighting_styles
from rules.abilities import Ability
from rules.classes import CharacterClass
from engine.character.character import Character
from content.spells import spell_classes as Spells
from content.items import armor, weapons
from rules.armor import ArmorType

STR, DEX, CON, INT, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.INTELLIGENCE,
    Ability.WISDOM,
    Ability.CHARISMA,
)


class TestArcaneWarrior:
    def test_rejects_the_same_cantrip_twice(self):
        with pytest.raises(ValueError):
            fighting_styles.ArcaneWarrior(Spells.RayOfFrost, Spells.RayOfFrost, INT)

    def test_rejects_physical_spellcasting_ability(self):
        with pytest.raises(ValueError):
            fighting_styles.ArcaneWarrior(Spells.MageHand, Spells.RayOfFrost, STR)


class TestArchery:
    def test_plus_two_to_ranged_attack(self, make_sources):
        sources = make_sources(dexterity=16)
        bow = weapons.Longbow(player_is_proficient=True)
        sources.add_effect(fighting_styles.Archery())
        character = Character(sources)
        assert bow.calculate_total_attack_roll_bonus_int(character) == 3 + 2 + 2

    def test_includes_simple_ranged(self, make_sources):
        sources = make_sources()
        dart = weapons.Dart()
        sources.add_effect(fighting_styles.Archery())
        character = Character(sources)
        assert sum(b for b, _ in dart.get_attack_roll_bonuses(character)) == 2

    def test_ignores_melee_and_thrown_melee(self, make_sources):
        sources = make_sources()
        sword, javelin = weapons.Longsword(), weapons.Javelin()
        sources.add_effect(fighting_styles.Archery())
        character = Character(sources)
        assert sword.get_attack_roll_bonuses(character) == []
        assert javelin.get_attack_roll_bonuses(character) == []

    def test_does_not_add_damage(self, make_sources):
        sources = make_sources(dexterity=16)
        bow = weapons.Longbow()
        sources.add_effect(fighting_styles.Archery())
        character = Character(sources)
        assert bow.calculate_damage_bonus_int(character) == 3

    def test_does_not_change_the_weapon(self, make_sources):
        # The bonus is recorded on the stat block, so a weapon shared between
        # builds (or characters) never carries it.
        sources = make_sources()
        bow = weapons.Longbow()
        sources.add_effect(fighting_styles.Archery())
        assert bow.attack_roll_bonuses == []


class TestDefense:
    def test_plus_one_ac_in_armor(self, make_sources):
        sources = make_sources(dexterity=14)
        sources.add_effect(armor.LeatherArmor())
        sources.add_effect(fighting_styles.Defense())
        character = Character(sources)
        assert character.calculate_armor_class() == 11 + 2 + 1

    def test_shield_alone_is_not_armor(self, make_sources):
        sources = make_sources(dexterity=14, armor_training=[ArmorType.SHIELD])
        sources.add_effect(armor.ShieldArmor())
        sources.add_effect(fighting_styles.Defense())
        character = Character(sources)
        assert character.calculate_armor_class() == 10 + 2 + 2

    def test_no_bonus_unarmored(self, make_sources):
        sources = make_sources(dexterity=14)
        sources.add_effect(fighting_styles.Defense())
        character = Character(sources)
        assert character.calculate_armor_class() == 10 + 2


class TestDueling:
    def test_adds_damage_not_attack(self, make_sources):
        sources = make_sources(strength=16, levels={CharacterClass.FIGHTER: 1})
        sword = weapons.Longsword(player_is_proficient=True)
        sources.add_effect(fighting_styles.Dueling())
        character = Character(sources)
        assert sword.calculate_total_attack_roll_bonus_int(character) == 3 + 2
        assert sword.calculate_damage_bonus_int(character) == 3 + 2

    def test_not_applied_to_two_handed(self, make_sources):
        sources = make_sources()
        greatsword = weapons.Greatsword()
        sources.add_effect(fighting_styles.Dueling())
        character = Character(sources)
        assert greatsword.get_attack_roll_bonuses(character) == []
        assert greatsword.get_damage_roll_bonuses(character) == []

    def test_not_applied_to_unarmed_strike(self, make_sources):
        sources = make_sources()
        strike = weapons.UnarmedStrike(player_is_proficient=True)
        sources.add_effect(fighting_styles.Dueling())
        character = Character(sources)
        assert strike.get_damage_roll_bonuses(character) == []

    def test_versatile_weapon_qualifies(self, make_sources):
        # Longsword can be wielded one-handed.
        sources = make_sources()
        sword = weapons.Longsword()
        sources.add_effect(fighting_styles.Dueling())
        character = Character(sources)
        assert sum(b for b, _ in sword.get_damage_roll_bonuses(character)) == 2

    def test_ignores_ranged(self, make_sources):
        sources = make_sources()
        bow = weapons.Longbow()
        sources.add_effect(fighting_styles.Dueling())
        character = Character(sources)
        assert bow.get_attack_roll_bonuses(character) == []
        assert bow.get_damage_roll_bonuses(character) == []


class TestThrownWeaponFighting:
    def test_adds_damage_not_attack(self, make_sources):
        sources = make_sources(strength=16)
        javelin = weapons.Javelin()
        sources.add_effect(fighting_styles.ThrownWeaponFighting())
        character = Character(sources)
        assert javelin.calculate_total_attack_roll_bonus_int(character) == 3
        assert javelin.calculate_damage_bonus_int(character) == 3 + 2

    def test_only_thrown_weapons(self, make_sources):
        sources = make_sources()
        sword = weapons.Longsword()
        sources.add_effect(fighting_styles.ThrownWeaponFighting())
        character = Character(sources)
        assert sword.get_attack_roll_bonuses(character) == []
        assert sword.get_damage_roll_bonuses(character) == []
