"""Feature.trigger: when a feature is used, shown as its card's Trigger tag."""

import pytest

from content.classes.fighter.fighter_features import ActionSurge
from content.classes.rogue.rogue_features import SneakAttack
from content.classes.sorcerer.sorcerer_features import Metamagic
from content.feats.origin_feats import Alert, Crafter, Healer, Lucky, Musician
from content.species.human import Resourceful
from engine.features.feature import (
    ActionType,
    Feature,
    FeatureActivation,
    FeatureTrigger,
)


def test_a_passive_feature_has_the_passive_trigger():
    feature = Feature("Quiet", trigger=FeatureTrigger.PASSIVE)

    assert feature.trigger is FeatureTrigger.PASSIVE
    assert feature.passive
    assert feature.trigger.label == "Passive"


def test_the_action_a_feature_costs_is_its_trigger():
    feature = Feature(
        "Quick", activation=FeatureActivation(action_type=ActionType.BONUS_ACTION)
    )

    assert feature.trigger is FeatureTrigger.BONUS_ACTION
    assert not feature.passive
    assert feature.trigger.label == "Bonus Action"


def test_the_no_action_cost_is_the_no_action_trigger():
    feature = Feature(
        "Free", activation=FeatureActivation(action_type=ActionType.NO_ACTION)
    )

    assert feature.trigger is FeatureTrigger.NO_ACTION
    assert feature.trigger.label == "No Action"


def test_every_trigger_has_a_label():
    for trigger in FeatureTrigger:
        assert trigger.label


def test_a_feature_that_says_neither_has_no_trigger():
    assert Feature("Plain").trigger is None


def test_an_action_trigger_is_refused_as_the_feature_s_own():
    with pytest.raises(ValueError, match="action_type"):
        Feature("Wrong", trigger=FeatureTrigger.ACTION)


@pytest.mark.parametrize(
    "feature, expected",
    [
        # "You gain Heroic Inspiration whenever you finish a Long Rest."
        (Resourceful(), FeatureTrigger.AFTER_LONG_REST),
        # Encouraging Song: "As you finish a Short or Long Rest, you can play
        # a song ..."
        (Musician(), FeatureTrigger.AFTER_SHORT_REST),
        # Fast Crafting: "When you finish a Long Rest, you can craft ..."
        (Crafter(["Smith", "Weaver", "Woodcarver"]), FeatureTrigger.AFTER_LONG_REST),
        # Battle Medic: "... tend to a creature ... as a Utilize action."
        (Healer(), FeatureTrigger.ACTION),
        # "On your turn, you can take one additional action" - no action.
        (ActionSurge(), FeatureTrigger.NO_ACTION),
        # "When you roll a d20 for a D20 Test, you can spend 1 Luck Point".
        (Lucky(), FeatureTrigger.NO_ACTION),
        # "... one creature you hit with an attack roll ..."
        (SneakAttack(), FeatureTrigger.ON_HIT),
        # "... to temporarily modify spells you cast."
        (Metamagic(), FeatureTrigger.ON_CAST),
        # "When you roll Initiative, you can add your Proficiency Bonus".
        (Alert(), FeatureTrigger.ON_INITIATIVE),
    ],
    ids=lambda value: value.name if isinstance(value, Feature) else value.label,
)
def test_the_rules_text_gives_the_trigger(feature, expected):
    assert feature.trigger is expected
