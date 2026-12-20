"""A Grants scope for tests: builders grant through one (engine/character/grants.py), so
a test granting a feature or spell to bare CharacterSources does too."""

from rules.abilities import Ability
from rules.classes import CharacterClass
from engine.character.character import Character
from engine.character.character_sources import CharacterSources
from engine.character.class_levels import ClassLevels
from engine.character.grants import Grants
from engine.records.grant_stamp import GrantKind


def grant(
    sources: CharacterSources,
    level: int = 1,
    granted_by: str = "Test",
    kind: GrantKind = GrantKind.OTHER,
) -> Grants:
    return Grants(sources, level, granted_by, kind)


def apply_level(
    level_builder, sources: CharacterSources, granted_by: str = "Test"
) -> None:
    """Run one class or subclass level builder the way ClassBuilder does:
    through a Grants scope stamped with that builder's level."""
    level_builder.add_features(grant(sources, level_builder.level, granted_by))


def apply_features(character, features, armors=()):
    """`character` with `features` (and `armors`) granted, validated."""
    sources = character.sources
    # Armor first on purpose: effects may apply in any order.
    for effect in [*armors, *features]:
        sources.add_effect(effect)
    return Character(sources).validate()


def cleric_with_channel_divinity() -> CharacterSources:
    """Bare sources with the Cleric's Channel Divinity granted, for a Cleric
    subclass level builder to extend.

    ClericWarLevel3/ClericKnowledgeLevel3.add_features() extend the Cleric's
    base Channel Divinity feature (extend_feature), so it must already be on
    the accumulator - exactly as ClassBuilder.create() guarantees by running
    base-class-level features (which add Channel Divinity at Cleric level 2)
    before subclass-level features."""
    from content.classes.cleric import cleric_features

    sources = CharacterSources(spell_casting_ability=Ability.WISDOM)
    grant(sources).add_feature(cleric_features.ChannelDivinity())
    return sources


def features_at(
    level_features_class, character_class: CharacterClass, class_level: int
):
    """Run one subclass Level<N> builder's add_features against a fresh sheet
    whose only fact is that `character_class` is at `class_level`, mirroring
    what BaseClassLevelFeatures.add_features does for a single level entry
    without needing a full StarterClassBuilder."""
    from content.classes import class_builder

    sources = CharacterSources(
        class_levels=ClassLevels(level_per_class={character_class: class_level})
    )
    blf = class_builder.BaseClassLevelFeatures(
        base_class_features_by_level={},
        subclass_features_by_level={
            level_features_class().level: level_features_class()
        },
    )
    blf.add_features(sources, character_class, class_builder.AppliedLevelFeatures())
    return Character(sources)


def granted(data, make_character):
    """A bare stat block with every feature of `data` applied - what the
    builder's features grant (proficiencies live on the stat block)."""
    sources = make_character(levels=dict(data.level_per_class)).sources
    for feature in data.iter_features_with_extensions():
        sources.add_effect(feature)
    return Character(sources)


def names_and_levels(data):
    """(spell, grant level) for every spell known. Spell names are str enums,
    so each compares (and hashes) equal to its own text: {"Command"} matches."""
    return [(s.name, s.grant_level) for s in data.spells]
