"""Features and level builders of the 2014 subclass in
content/classes/barbarian/subclasses_2014/barbarian_path_of_the_storm_herald.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

import pytest
from engine.character.character import Character
from content.classes.barbarian.subclasses_2014 import barbarian_path_of_the_storm_herald
from rules.classes import BarbarianStormEnvironment
from rules.damage import DamageType


class TestPromisedPassiveBenefits:
    """Always-on benefits in the feature text that used to be description-only."""

    @pytest.mark.parametrize(
        "environment, damage_type",
        [
            (BarbarianStormEnvironment.DESERT, DamageType.FIRE),
            (BarbarianStormEnvironment.SEA, DamageType.LIGHTNING),
            (BarbarianStormEnvironment.TUNDRA, DamageType.COLD),
        ],
    )
    def test_storm_soul_resistance_by_environment(
        self, make_sources, environment, damage_type
    ):
        # "Desert. You gain resistance to fire damage... Sea. ...lightning...
        # Tundra. ...cold"
        sources = make_sources()
        sources.add_effect(barbarian_path_of_the_storm_herald.StormSoul(environment))
        character = Character(sources)
        assert list(character.damage_resistances()) == [damage_type]
