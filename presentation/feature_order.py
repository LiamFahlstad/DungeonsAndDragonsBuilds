"""The one order the sheet lists feature cards and nested extensions in -
never the order they were granted in."""

from engine.character.character import Character
from engine.features.feature import Feature


def feature_sort_key(character: Character, feature: Feature) -> tuple:
    """Passive last, then by name, then by who granted it (GrantKind order,
    then the source's name)."""
    stamp = character.stamp_of(feature)
    return (
        feature.passive,
        feature.name,
        stamp.kind.sheet_rank,
        stamp.granted_by,
    )


def ordered_extensions(character: Character, feature: Feature) -> list[Feature]:
    """The extensions granted onto `feature`, by grant level, then in the
    sheet's order (feature_sort_key)."""

    def by_level_then_sheet_order(extension: Feature) -> tuple:
        level = character.stamp_of(extension).level
        return (level, feature_sort_key(character, extension))

    return sorted(character.extensions_of(feature), key=by_level_then_sheet_order)


def ordered_descendants(
    character: Character, feature: Feature
) -> list[tuple[Feature, Feature]]:
    """Every (parent, extension) pair under `feature`, depth-first, each
    level in ordered_extensions' order: an extension's own extensions come
    right after it (Physician's Touch after Hand of Harm, an extension of
    Monk's Focus)."""
    pairs = []
    for extension in ordered_extensions(character, feature):
        pairs.append((feature, extension))
        pairs += ordered_descendants(character, extension)
    return pairs
