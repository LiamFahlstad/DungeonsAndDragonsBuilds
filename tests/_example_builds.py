"""Example builds (builds/examples/) rebuilt for a test, optionally at a lower
class level, and what a built character was granted."""

from building.character_builder import BuildClass
from engine.character.character import Character


def build_example(build_class: BuildClass, class_level: int | None = None) -> Character:
    """Build an example character, optionally capping the starter class level."""
    builder = build_class()
    if class_level is not None:
        builder.starter_class_builder.base_class_level = class_level
    return builder.build().validate()


def feature_names(character: Character) -> list[str]:
    return [f.name for f in character.iter_features_with_extensions()]


def spell_levels(character: Character) -> dict[str, int]:
    return {spell.name: spell.grant_level for spell in character.spells}
