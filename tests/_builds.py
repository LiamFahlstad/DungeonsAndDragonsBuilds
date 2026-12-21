"""Every build the tests iterate: ALL_BUILDS (name -> builder class, from
builds/catalog.py), BUILD_PARAMS (the names, sorted, for parametrize) and
build(name)."""

from builds.catalog import ALL_BUILDS
from engine.character.character import Character

BUILD_PARAMS = sorted(ALL_BUILDS)


def build(name: str) -> Character:
    """A fresh Character for the build registered as `name`."""
    return ALL_BUILDS[name]().build()
