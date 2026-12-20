"""The features that make a creature, together: each is the only summoning
feature in its example build. Each feature's SummonSpec is tested with its
subclass (tests/content/classes/<class>/subclasses*/)."""

import pytest
from content.classes.artificer.subclasses.artificer_battle_smith import SteelDefender
from content.classes.ranger.subclasses.ranger_beast_master import PrimalCompanion
from content.classes.warlock.subclasses.warlock_vestige import VestigeCompanion
from content.classes.bard.subclasses_2014.bard_creation import AnimatingPerformance
from content.classes.druid.subclasses_2014.druid_wildfire import SummonWildfireSpirit
from content.classes.fighter.subclasses_2014.fighter_echo_knight import ManifestEcho
from tests._summons import cached_build

BATTLE_SMITH_BUILD = "Y2024_Artificer_BattleSmith_PetraGearhollow"

WILDFIRE_BUILD = "Y2014DruidWildfireEmberAshgroveCharacterBuilder"

VESTIGE_BUILD = "Y2024WarlockVestigeOrsolyaHollowvowCharacterBuilder"

BEAST_MASTER_BUILD = "Y2024RangerBeastMasterFennWildstriderCharacterBuilder"

CREATION_BUILD = "Y2014BardCreationPiperWrenhollowCharacterBuilder"

ECHO_KNIGHT_BUILD = "Y2014FighterEchoKnightLucianMirrorstrikeCharacterBuilder"


@pytest.mark.parametrize(
    "build_name, feature_type",
    [
        (BATTLE_SMITH_BUILD, SteelDefender),
        (WILDFIRE_BUILD, SummonWildfireSpirit),
        (VESTIGE_BUILD, VestigeCompanion),
        (BEAST_MASTER_BUILD, PrimalCompanion),
        (CREATION_BUILD, AnimatingPerformance),
        (ECHO_KNIGHT_BUILD, ManifestEcho),
    ],
    ids=lambda v: v if isinstance(v, str) else v.__name__,
)
def test_the_summoning_feature_is_the_only_one_in_its_build(
    build_name: str, feature_type: type
):
    sheet = cached_build(build_name)
    summoners = [f for f in sheet.iter_features_with_extensions() if f.summons(sheet)]
    assert [type(f) for f in summoners] == [feature_type]
