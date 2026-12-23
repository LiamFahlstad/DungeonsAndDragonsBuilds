"""What the class-feature tests share: every class and subclass built with
the Creator's defaults, once per session, and the features only a pick
between classes grants (tests/content/classes/test_granted_features.py
checks them; tests/content/test_improved_descriptions_render.py renders
them)."""

import functools

import attr

from character_creator.registry import CHOICES
from content.classes.catalog import CLASSES, SUBCLASSES
from content.classes.class_builder import LevelFeatures
from content.classes.cleric import cleric, cleric_features
from content.classes.default_builds import DefaultBuild, build_with_defaults
from content.classes.druid import druid, druid_features
from content.classes.ranger.subclasses import ranger_hunter
from engine.features.feature import Feature


@attr.frozen
class Pick:
    """A pick between classes in a level (`divine_order: A | B`) whose
    other member grants the feature, so the default build doesn't."""

    level_class: type[LevelFeatures]
    field: str
    choice: type


# The features only a pick between classes grants. A class pick from a list
# (a maneuver, an arcane shot) is read from the field's annotation and the
# Creator's CHOICES instead.
CHOSEN: dict[type[Feature], Pick] = {
    cleric_features.DivineOrderThaumaturge: Pick(
        cleric.ClericLevel1, "divine_order", cleric.DivineOrderThaumaturgeChoice
    ),
    cleric_features.PotentSpellcasting: Pick(
        cleric.ClericLevel7, "blessed_strikes", cleric.ClericPotentSpellcastingChoice
    ),
    druid_features.PrimalStrike: Pick(
        druid.DruidLevel7, "elemental_fury", druid.PrimalStrikeChoice
    ),
    ranger_hunter.HordeBreaker: Pick(
        ranger_hunter.RangerHunterLevel3,
        "hunters_prey",
        ranger_hunter.HordeBreakerChoice,
    ),
    ranger_hunter.MultiattackDefense: Pick(
        ranger_hunter.RangerHunterLevel7,
        "defensive_tactics",
        ranger_hunter.MultiattackDefenseChoice,
    ),
}


@functools.cache
def default_builds() -> tuple[DefaultBuild, ...]:
    """Every class and subclass built to level 20 with the Creator's
    defaults, once per test session (about 3 seconds)."""
    return tuple(build_with_defaults(entry, CHOICES) for entry in CLASSES + SUBCLASSES)
