"""
Ability score increases: ASI, +1 general feats, 2024 background bonus, and the
level-20 capstones. Limits come from the 2024 PHB rule text:
- ASI: +2 to one score or +1 to two, "can't increase above 20".
- Half-feats: "+1, to a maximum of 20".
- Background: "+2 to one and +1 to another, or +1 to all three"; none above 20.
- Primal Champion / Body and Mind: "+4 ... maximum for those scores is 25".
"""

import pytest

from character_content.features.character_feats import backgrounds, general_feats
from character_content.features.class_features.barbarian.barbarian_features import (
    PrimalChampion,
)
from character_content.features.class_features.monk.monk_features import BodyAndMind
from rules.abilities import Ability
from engine.character.character import Character

STR, DEX, CON, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.WISDOM,
    Ability.CHARISMA,
)


class TestAbilityScoreImprovement:
    def test_plus_two_to_one(self, make_sources):
        sources = make_sources(strength=16)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 2)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 18

    def test_plus_one_to_two(self, make_sources):
        sources = make_sources(strength=15, constitution=13)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 1), (CON, 1)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 16
        assert character.get_ability_score(CON) == 14

    def test_capped_at_20(self, make_sources):
        sources = make_sources(strength=19)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 2)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 20

    def test_no_effect_at_20(self, make_sources):
        sources = make_sources(strength=20)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 2)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 20

    def test_does_not_lower_score_already_above_20(self, make_sources):
        sources = make_sources(strength=22)
        sources.add_effect(general_feats.AbilityScoreImprovement([(STR, 2)]))
        character = Character(sources)
        assert character.get_ability_score(STR) == 22

    @pytest.mark.parametrize(
        "bonuses",
        [
            [(STR, 3)],
            [(STR, 1)],
            [(STR, 3), (DEX, -1)],
            [(STR, 1), (DEX, 1), (CON, 1)],
        ],
        ids=["plus3", "only1", "negative", "three_abilities"],
    )
    def test_invalid_choices_rejected(self, bonuses):
        with pytest.raises(ValueError):
            general_feats.AbilityScoreImprovement(bonuses)


class TestHalfFeat:
    def test_plus_one(self, make_sources):
        sources = make_sources(charisma=15)
        sources.add_effect(general_feats.Actor(character_level=4, ability=CHA))
        character = Character(sources)
        assert character.get_ability_score(CHA) == 16

    def test_capped_at_20(self, make_sources):
        sources = make_sources(charisma=20)
        sources.add_effect(general_feats.Actor(character_level=4, ability=CHA))
        character = Character(sources)
        assert character.get_ability_score(CHA) == 20

    def test_level_prerequisite(self):
        with pytest.raises(ValueError):
            general_feats.Actor(character_level=3, ability=CHA)

    def test_wrong_ability_rejected(self):
        with pytest.raises(ValueError):
            general_feats.Actor(character_level=4, ability=STR)


class TestBackgroundBonus:
    @pytest.mark.parametrize(
        "bonuses",
        [[(STR, 2), (CON, 1)], [(STR, 1), (DEX, 1), (CON, 1)]],
        ids=["two_one", "one_one_one"],
    )
    def test_valid_splits(self, make_sources, bonuses):
        sources = make_sources()
        sources.add_effect(backgrounds.FreeBackgroundAbilityBonus(bonuses))
        character = Character(sources)
        assert sum(character.get_ability_score(a) - 10 for a in Ability) == 3

    @pytest.mark.parametrize(
        "bonuses",
        [[(STR, 3)], [(STR, 2), (STR, 1)], [(STR, 2)], [(STR, 4), (DEX, -1)]],
        ids=["plus3", "plus3_split", "total2", "negative"],
    )
    def test_invalid_splits_rejected(self, bonuses):
        with pytest.raises(ValueError):
            backgrounds.FreeBackgroundAbilityBonus(bonuses)


class TestCapstones:
    def test_primal_champion_plus_four(self, make_sources):
        sources = make_sources(strength=20, constitution=18)
        sources.add_effect(PrimalChampion())
        character = Character(sources)
        assert character.get_ability_score(STR) == 24
        assert character.get_ability_score(CON) == 22

    def test_primal_champion_max_25(self, make_sources):
        sources = make_sources(strength=23)
        sources.add_effect(PrimalChampion())
        character = Character(sources)
        assert character.get_ability_score(STR) == 25

    def test_body_and_mind_max_25(self, make_sources):
        sources = make_sources(dexterity=22, wisdom=20)
        sources.add_effect(BodyAndMind())
        character = Character(sources)
        assert character.get_ability_score(DEX) == 25
        assert character.get_ability_score(WIS) == 24
