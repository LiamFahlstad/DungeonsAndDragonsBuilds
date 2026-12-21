"""Features and level builders of the 2014 subclass in
content/classes/cleric/subclasses_2014/cleric_order.py.
Like every subclass here, it starts at level 3 (house rule).

Expected values come from its 2014 text (PHB, Xanathar's, Tasha's;
SourceTexts/SubclassTexts2014/), never from the engine's own output."""

import pytest
from builds.examples.y2014_cleric_death_mortimer_grimvale import (
    Y2014ClericDeathMortimerGrimvaleCharacterBuilder,
)
from builds.examples.y2014_cleric_forge_brenna_hearthforge import (
    Y2014ClericForgeBrennaHearthforgeCharacterBuilder,
)
from builds.examples.y2014_cleric_nature_willowdale_fernstep import (
    Y2014ClericNatureWillowdaleFernstepCharacterBuilder,
)
from builds.examples.y2014_cleric_order_castellan_trueward import (
    Y2014ClericOrderCastellanTruewardCharacterBuilder,
)
from builds.examples.y2014_cleric_peace_halcyon_meadowlight import (
    Y2014ClericPeaceHalcyonMeadowlightCharacterBuilder,
)
from builds.examples.y2014_cleric_tempest_storm_wavecrest import (
    Y2014ClericTempestStormWavecrestCharacterBuilder,
)
from builds.examples.y2014_cleric_twilight_vesper_nightsong import (
    Y2014ClericTwilightVesperNightsongCharacterBuilder,
)
from content.classes.cleric.subclasses_2014.cleric_order import ClericOrderLevel3
from content.classes.cleric.subclasses_2014 import cleric_order
from content.classes.cleric import cleric_features
from rules.armor import ArmorType
from rules.classes import CharacterClass
from tests._grants import features_at, granted

# ── Blessed Strikes: the 2024 base feature replaces the 2014 domain version ───


class TestClericDomainBonusProficiencies:
    """Every 2014 Cleric domain below grants a proficiency as its very first
    feature ("You gain proficiency with heavy armor[...]"). The feature itself
    grants it (Feature.apply), so it reaches the stat block's proficiencies."""

    def test_order_domain_heavy_armor(self, make_character):
        character = granted(
            features_at(ClericOrderLevel3, CharacterClass.CLERIC, 3), make_character
        )
        assert ArmorType.HEAVY in character.armor_training()


class TestBlessedStrikesComesFromBaseClassOnly:
    """House rule: the 2024 base Cleric's level-7 Blessed Strikes (Divine Strike
    or Potent Spellcasting) overrides every 2014 domain's level-8 Divine Strike
    / Potent Spellcasting, so a 2014-domain Cleric has exactly one of them."""

    @pytest.mark.parametrize(
        "build_class",
        [
            Y2014ClericDeathMortimerGrimvaleCharacterBuilder,
            Y2014ClericForgeBrennaHearthforgeCharacterBuilder,
            Y2014ClericNatureWillowdaleFernstepCharacterBuilder,
            Y2014ClericOrderCastellanTruewardCharacterBuilder,
            Y2014ClericPeaceHalcyonMeadowlightCharacterBuilder,
            Y2014ClericTempestStormWavecrestCharacterBuilder,
            Y2014ClericTwilightVesperNightsongCharacterBuilder,
        ],
    )
    def test_single_blessed_strike(self, build_class):
        data = build_class().build()
        strikes = [
            f
            for f in data.features
            if f.name in ("Divine Strike", "Potent Spellcasting")
        ]
        assert len(strikes) == 1

    def test_orders_wrath_rides_on_base_divine_strike(self):
        data = Y2014ClericOrderCastellanTruewardCharacterBuilder().build()
        base_strikes = data.get_features_by_type(cleric_features.DivineStrike)
        if base_strikes:
            assert any(
                isinstance(child, cleric_order.OrdersWrath)
                for child in data.extensions_of(base_strikes[0])
            )
