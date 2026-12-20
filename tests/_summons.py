"""Builds and the summoning features in them, for the tests of what a feature
summons (its SummonSpec, engine/spells/summons.py)."""

from functools import cache

from engine.features.feature import Feature
from engine.spells.summons import SummonSpec
from tests._snapshot_helpers import build


@cache
def cached_build(build_name: str):
    """The registered build `build_name`, built once per test run."""
    return build(build_name)


def feature_of(sheet, feature_type: type) -> Feature:
    """The one feature of `feature_type` on `sheet`."""
    (feature,) = [f for f in sheet.features if isinstance(f, feature_type)]
    return feature


def only_spec(sheet, feature_type: type) -> SummonSpec:
    """The one SummonSpec the `feature_type` feature on `sheet` returns."""
    (spec,) = feature_of(sheet, feature_type).summons(sheet)
    return spec
