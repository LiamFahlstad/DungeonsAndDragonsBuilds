"""A Grants scope for tests: builders grant through one (engine/character/grants.py), so
a test granting a feature or spell to bare CharacterSources does too."""

from rules.abilities import Ability
from engine.character.character import Character
from engine.character.character_sources import CharacterSources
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
    from character_content.features.class_features.cleric import cleric_features

    sources = CharacterSources(spell_casting_ability=Ability.WISDOM)
    grant(sources).add_feature(cleric_features.ChannelDivinity())
    return sources
