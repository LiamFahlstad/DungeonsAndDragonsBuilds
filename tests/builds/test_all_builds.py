"""
Every registered build (run_character_creator.BuildSelector) and every example
build (builds/examples) must build and produce a sane stat block. These are
broad smoke/invariant checks - they catch import errors, deleted classes and
rebuild side effects across all ~160 builds, not per-build numbers.

No sheet is written to Output/.
"""

import inspect
import sys

import pytest

from engine.character.character import Character

from character_content.classes.base_classes import class_builder as builder_types
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from run_character_creator import BuildSelector, ExampleSelector

ALL_BUILDS = {**BuildSelector.builds(), **ExampleSelector.builds()}

BUILD_PARAMS = sorted(ALL_BUILDS)

# PHB proficiency bonus by total character level.
PHB_PROFICIENCY_BONUS = {
    **dict.fromkeys(range(1, 5), 2),
    **dict.fromkeys(range(5, 9), 3),
    **dict.fromkeys(range(9, 13), 4),
    **dict.fromkeys(range(13, 17), 5),
    **dict.fromkeys(range(17, 21), 6),
}


def _stats(data, character):
    return (
        {a: character.get_ability_score(a) for a in Ability},
        {s: character.get_skill_modifier(s) for s in Skill},
        {a: character.get_saving_throw_modifier(a) for a in Ability},
        character.calculate_hit_points(),
        character.calculate_armor_class(),
        character.calculate_initiative(),
        dict(character.spell_slots),
        dict(character.pact_magic_slots),
        [
            (
                w.name,
                w.calculate_total_attack_roll_bonus_int(character),
                w.calculate_damage_bonus_int(character),
            )
            for w in data.weapons
        ],
    )


@pytest.mark.parametrize("name", BUILD_PARAMS)
def test_build_and_invariants(name):
    data = ALL_BUILDS[name]().build()
    character = data.validate()

    level = data.character_level
    assert 1 <= level <= 20
    assert character.get_proficiency_bonus() == PHB_PROFICIENCY_BONUS[level]
    assert character.calculate_hit_points() >= level
    assert all(1 <= character.get_ability_score(a) <= 30 for a in Ability)
    assert character.calculate_armor_class() >= 5
    assert data.character_name and data.character_subclass


@pytest.mark.parametrize("name", BUILD_PARAMS)
def test_rebuild_is_idempotent(name):
    builder = ALL_BUILDS[name]()
    first = builder.build()
    first_stats = _stats(first, first.validate())

    # Same builder instance again, then a character rebuilt from its sources.
    second = builder.build()
    assert _stats(second, second.validate()) == first_stats
    rebuilt = Character(second.sources)
    assert _stats(rebuilt, rebuilt.validate()) == first_stats


# PHB spellcasting ability per class.
PHB_SPELLCASTING_ABILITY = {
    CharacterClass.ARTIFICER: Ability.INTELLIGENCE,
    CharacterClass.BARD: Ability.CHARISMA,
    CharacterClass.CLERIC: Ability.WISDOM,
    CharacterClass.DRUID: Ability.WISDOM,
    CharacterClass.PALADIN: Ability.CHARISMA,
    CharacterClass.RANGER: Ability.WISDOM,
    CharacterClass.SORCERER: Ability.CHARISMA,
    CharacterClass.WARLOCK: Ability.CHARISMA,
    CharacterClass.WIZARD: Ability.INTELLIGENCE,
}


@pytest.mark.parametrize("name", BUILD_PARAMS)
def test_single_class_caster_uses_class_ability(name):
    # Regression: build() used to overwrite the class's ability with the
    # highest raw mental score (7 Paladins ended up casting with Wisdom).
    data = ALL_BUILDS[name]().build()
    base_class = data.base_class
    if (
        len(data.level_per_class) != 1
        or base_class is None
        or base_class not in PHB_SPELLCASTING_ABILITY
    ):
        return
    assert data.spell_casting_ability == PHB_SPELLCASTING_ABILITY[base_class]


@pytest.mark.parametrize("name", BUILD_PARAMS)
def test_every_feature_renders(name):
    # Descriptions are only evaluated when a sheet is written, so a broken
    # get_description (missing import, deleted helper) otherwise goes unseen.
    data = ALL_BUILDS[name]().build()
    character = data.validate()
    for feature in data.iter_features_with_extensions():
        description = feature.get_description(character)
        assert description is None or isinstance(description, str), feature.name
        feature.get_improved_description(character)


# Features that grant proficiency *and* Expertise: picking a skill you already
# have still gains the Expertise, so the overlap isn't wasted.
_EXPERTISE_GRANTING = {"BlessingsOfKnowledge"}


@pytest.mark.parametrize("name", BUILD_PARAMS)
def test_no_wasted_skill_proficiency(name, monkeypatch):
    # PHB: gaining a proficiency you already have from another source means
    # choosing a different one instead - a build shouldn't pick it twice.
    import inspect

    from engine.features.feature import Feature
    from engine.ledger.skills import Skills

    original = Skills.add_skill_proficiency
    wasted = []

    def recording(self, skill):
        if self.is_proficient(skill):
            source = next(
                (
                    type(frame.frame.f_locals["self"]).__name__
                    for frame in inspect.stack()[1:15]
                    if isinstance(frame.frame.f_locals.get("self"), Feature)
                ),
                "?",
            )
            if source not in _EXPERTISE_GRANTING:
                wasted.append((skill.name, source))
        return original(self, skill)

    monkeypatch.setattr(Skills, "add_skill_proficiency", recording)
    ALL_BUILDS[name]().build().validate()
    assert wasted == []


def _class_builders(build):
    builders = []
    for value in vars(build).values():
        if isinstance(value, builder_types.ClassBuilder):
            builders.append(value)
        elif isinstance(value, (list, tuple)):
            builders += [v for v in value if isinstance(v, builder_types.ClassBuilder)]
    return builders


def _subclass_levels_defined(module) -> dict[int, str]:
    """{level: class name} for every SubclassLevelN builder in a subclass module."""
    levels = {}
    for name, cls in inspect.getmembers(module, inspect.isclass):
        if cls.__module__ != module.__name__:
            continue
        for base in cls.__mro__[1:]:
            suffix = base.__name__.removeprefix("SubclassLevel")
            if base.__name__.startswith("SubclassLevel") and suffix.isdigit():
                levels[int(suffix)] = name
                break
    return levels


@pytest.mark.parametrize("name", BUILD_PARAMS)
def test_no_subclass_level_is_skipped(name):
    # A subclass level missing from subclass_features_by_level is silently
    # skipped by BaseClassLevelFeatures.add_features, so the character loses
    # that level's features and always-prepared spells without any error.
    for class_builder in _class_builders(ALL_BUILDS[name]()):
        subclass_levels = (
            class_builder.base_class_level_features.subclass_features_by_level
        )
        if not subclass_levels:
            continue
        module = sys.modules[type(next(iter(subclass_levels.values()))).__module__]
        missing = [
            (level, cls_name)
            for level, cls_name in sorted(_subclass_levels_defined(module).items())
            if level <= class_builder.base_class_level and level not in subclass_levels
        ]
        assert not missing, f"{name}: missing subclass levels {missing}"
