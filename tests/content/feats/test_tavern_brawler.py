"""
Tavern Brawler's Enhanced Unarmed Strike (2024 PHB): "When you hit with your
Unarmed Strike and deal damage, you can deal Bludgeoning damage equal to 1d4
plus your Strength modifier instead of the normal damage."

The sheet shows it only where it beats the strike's own die: the default 1
becomes 1d4 + Strength, a Monk's Martial Arts die (d6+, maybe with Dexterity)
is left alone. Neither depends on the order the features apply in.
"""

import itertools

import pytest

from content.feats.origin_feats import TavernBrawler
from content.classes.monk.monk_features import MartialArts
from content.items import weapons
from rules.abilities import Ability
from rules.classes import CharacterClass
from rules.weapons import WeaponDamageRolls
from engine.character.character import Character


def _damage(strike, character):
    return (
        strike.get_damage_roll(character),
        strike.calculate_damage_bonus_int(character),
    )


def _character(make_sources, effects, **scores):
    sources = make_sources(**scores)
    for effect in effects:
        sources.add_effect(effect)
    return Character(sources)


class TestEnhancedUnarmedStrike:
    def test_default_strike_becomes_1d4_plus_strength(self, make_sources):
        character = _character(
            make_sources, [TavernBrawler()], strength=16, dexterity=18
        )
        strike = weapons.UnarmedStrike(player_is_proficient=True)
        assert _damage(strike, character) == (WeaponDamageRolls.D4, 3)

    def test_uses_strength_even_when_the_strike_uses_dexterity(self, make_sources):
        # The feat's damage is always "1d4 plus your Strength modifier".
        character = _character(
            make_sources, [TavernBrawler()], strength=14, dexterity=18
        )
        strike = weapons.UnarmedStrike(ability=Ability.DEXTERITY)
        assert _damage(strike, character) == (WeaponDamageRolls.D4, 2)

    def test_attack_roll_is_unchanged(self, make_sources):
        without = _character(make_sources, [], strength=16)
        with_feat = _character(make_sources, [TavernBrawler()], strength=16)
        strike = weapons.UnarmedStrike(player_is_proficient=True)
        assert strike.calculate_total_attack_roll_bonus_int(
            with_feat
        ) == strike.calculate_total_attack_roll_bonus_int(without)

    def test_martial_arts_die_is_left_alone(self, make_sources):
        # A level 1 Monk's Martial Arts die (1d6 + Dex) beats the feat's 1d4 + Str.
        character = _character(
            make_sources,
            [TavernBrawler(), MartialArts()],
            strength=16,
            dexterity=18,
            levels={CharacterClass.MONK: 1},
        )
        strike = weapons.UnarmedStrike(
            ability=Ability.DEXTERITY, damage_roll=WeaponDamageRolls.D6
        )
        assert _damage(strike, character) == (WeaponDamageRolls.D6, 4)

    def test_other_weapons_are_unaffected(self, make_sources):
        character = _character(make_sources, [TavernBrawler()], strength=16)
        club = weapons.Club()
        assert _damage(club, character) == (WeaponDamageRolls.D4, 3)
        dart = weapons.Dart()
        assert dart.get_damage_roll(character) == WeaponDamageRolls.D4

    def test_without_the_feat_the_strike_deals_1(self, make_sources):
        character = _character(make_sources, [], strength=16)
        strike = weapons.UnarmedStrike(player_is_proficient=True)
        assert _damage(strike, character) == (WeaponDamageRolls.D1, 3)

    def test_the_weapon_is_never_changed(self, make_sources):
        character = _character(make_sources, [TavernBrawler()], strength=16)
        strike = weapons.UnarmedStrike(player_is_proficient=True)
        strike.get_damage_roll(character)
        assert strike.damage_roll == WeaponDamageRolls.D1


@pytest.mark.parametrize(
    "monk_level, expected",
    [
        (1, (WeaponDamageRolls.D6, 4)),
        (5, (WeaponDamageRolls.D8, 4)),
        (11, (WeaponDamageRolls.D10, 4)),
    ],
)
def test_order_insensitive(make_sources, monk_level, expected):
    """Tavern Brawler before or after Martial Arts gives the same strike: the
    Martial Arts die for the Monk level + Dexterity, better than the feat's
    1d4 + Strength."""
    results = set()
    for order in itertools.permutations([TavernBrawler, MartialArts]):
        character = _character(
            make_sources,
            [feature() for feature in order],
            strength=16,
            dexterity=18,
            levels={CharacterClass.MONK: monk_level},
        )
        strike = weapons.UnarmedStrike()
        results.add(_damage(strike, character))
    assert results == {expected}
