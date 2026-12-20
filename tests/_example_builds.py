"""Example builds (builds/examples/) rebuilt for a test, optionally at a lower
class level, and what a built character was granted."""

import importlib
from typing import Any

from building.character_builder import CharacterBuilder
from engine.character.character import Character


def build_example(module_name: str, class_level: int | None = None) -> Character:
    """Build an example character, optionally capping the starter class level."""
    module = importlib.import_module(f"builds.examples.{module_name}")
    builder_class: type[Any] = [
        value
        for value in vars(module).values()
        if isinstance(value, type)
        and issubclass(value, CharacterBuilder)
        and value is not CharacterBuilder
    ][0]
    builder = builder_class()
    if class_level is not None:
        builder.starter_class_builder.base_class_level = class_level
    return builder.build().validate()


def feature_names(character: Character) -> list[str]:
    return [f.name for f in character.iter_features_with_extensions()]


def spell_levels(character: Character) -> dict[str, int]:
    return {spell.name: spell.grant_level for spell in character.spells}
