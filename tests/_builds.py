"""Every build the tests iterate: ALL_BUILDS (name -> builder class),
BUILD_PARAMS (the names, sorted, for parametrize) and build(name).

Built from run_character_creator's BuildSelector and ExampleSelector for now;
explicit-over-implicit Step 2 (Notes/explicit-over-implicit-plan.md) will read
builds/catalog.py here instead.
"""

from engine.character.character import Character
from run_character_creator import BuildSelector, ExampleSelector

ALL_BUILDS = {**BuildSelector.builds(), **ExampleSelector.builds()}
BUILD_PARAMS = sorted(ALL_BUILDS)


def build(name: str) -> Character:
    """A fresh Character for the build registered as `name`."""
    return ALL_BUILDS[name]().build()
