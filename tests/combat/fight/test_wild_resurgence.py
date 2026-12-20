"""Wild Resurgence (Druid 5) in a fight: "Once on each of your turns, if you
have no uses of Wild Shape left, you can give yourself one use by expending
a spell slot (no action required)." Its picker row gives the use back
(combat/fight/effects_given.py's regain_feature_uses); the slot is spent by
hand."""

from combat.definitions import Phase
from combat.fight.asker import ScriptedAsker
from combat.fight.picker.effect_options import effect_options
from combat.fight.saves import EffectOption
from combat.fight.effects_given import regain_feature_uses
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.new_combatant import combatant_from_character
from combat.fight.step import Step
from combat.fight.wild_shape import wild_shape_feature, wild_shape_uses_left
from tests._snapshot_helpers import build

# Circle of the Land Druid 20.
LAND = "Y2024DruidLandRowanThistledownCharacterBuilder"
ROW = "Wild Resurgence: Spell Slot into Wild Shape"


def _row(char: dict, name: str) -> EffectOption:
    return next(
        option
        for _, options in effect_options(char, all_spells=[])
        for option in options
        if option.name == name
    )


def test_wild_resurgence_gives_one_use_of_wild_shape_when_none_are_left():
    druid = combatant_from_character(build(LAND))
    feature = wild_shape_feature(druid)
    assert feature is not None
    druid["feature_uses_used"] = {feature.name: wild_shape_uses_left(druid)}
    assert wild_shape_uses_left(druid) == 0
    row = _row(druid, ROW)
    assert not row.counts_uses  # it spends no use of Wild Shape
    step = Step(
        Fight(characters=[druid], initiative_order=[druid], phase=Phase.COMBAT),
        RecordingLogger(),
        ScriptedAsker(),
    )

    regain_feature_uses(step, druid, row)
    assert wild_shape_uses_left(druid) == 1

    # With one left, it gives nothing more.
    regain_feature_uses(step, druid, row)
    assert wild_shape_uses_left(druid) == 1
