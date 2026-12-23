"""Most feats, species traits and fighting styles, and many subclasses, are
taken by no build, so the sheet tests never render their improved
descriptions. Build each one here, with constructor arguments synthesized
from its signature, and render it.

The features come from the lists: what each class and subclass grants at
levels 1-20 (tests/_class_features.py), every option a
pick offers (the Creator's CHOICES: feats, Epic Boons, maneuvers, ...).
Species traits and background features are in no list, so they are swept."""

import enum
import inspect
import typing

import pytest

from character_creator.registry import CHOICES
from content import backgrounds
from content.feats import fighting_styles
from content.spells import lists
from rules.abilities import Ability, Skill
from rules.classes import CharacterClass
from rules.damage import DamageType
from engine.features.feature import Feature
from engine.spells.spell_list import choice_list
from sheets.feature_cards import improved_description_to_html
from tests._builds import ALL_BUILDS
from tests._source_sweep import classes_defined_in, classes_defined_under
from tests._class_features import CHOSEN, default_builds


def _features() -> tuple[type[Feature], ...]:
    """Every feature to render, each once, in a fixed order (xdist workers
    must collect the same tests)."""
    granted = [feature for build in default_builds() for feature in build.features()]
    options = [
        option
        for options in CHOICES.values()
        for option in options
        if issubclass(option, Feature)
    ]
    unlisted = classes_defined_under("content.species", Feature) + classes_defined_in(
        backgrounds, Feature
    )
    return tuple(dict.fromkeys(granted + list(CHOSEN) + options + list(unlisted)))


def _argument(cls, name, annotation, damage_type=DamageType.NECROTIC):
    """A valid value for one constructor parameter."""
    if name == "character_level":
        return 20
    if name == "distance":
        return 60
    if name == "ability" and hasattr(cls, "_ABILITIES"):
        return cls._ABILITIES[0]
    if annotation is Ability:
        return Ability.WISDOM
    if annotation is DamageType:
        valid = getattr(cls, "VALID_DAMAGE_TYPES", None) or [damage_type]
        return sorted(valid, key=lambda d: d.value)[0]
    if annotation is Skill:
        # A feature limited to a few skills names them in SKILL_POOL or
        # VALID_SKILLS; numbered skill parameters (skill_1, skill_2, ...)
        # must differ.
        pool = getattr(cls, "SKILL_POOL", None) or getattr(cls, "VALID_SKILLS", None)
        if not pool:
            if not name[-1].isdigit():
                return Skill.INSIGHT
            return list(Skill)[int(name[-1]) - 1]
        return pool[-1] if name.endswith("2") else pool[0]
    if annotation is str:
        return name
    spell_list = choice_list(annotation)
    if spell_list is not None:
        # A spell choice (Annotated[SpellPick, LIST]): two picks from one
        # list (two cantrips) must differ.
        spells = list(spell_list)
        return spells[0] if name.endswith("1") or not name[-1].isdigit() else spells[-1]
    options = typing.get_args(annotation) or (annotation,)
    for option in options:
        if inspect.isclass(option) and issubclass(option, enum.Enum):
            members = list(option)
            # Two parameters of the same enum (two cantrips) must differ.
            return (
                members[0]
                if name.endswith("1") or not name[-1].isdigit()
                else members[-1]
            )
    raise LookupError(f"{cls.__name__}: no value for {name}: {annotation}")


def _build(cls):
    """Necrotic suits one feat's damage-type choice, Fire the others'."""
    try:
        return _build_with(cls, DamageType.NECROTIC)
    except ValueError:
        return _build_with(cls, DamageType.FIRE)


# Magic Initiate checks its spell names against the chosen class's lists,
# which a parameter's name and type can't tell.
_MAGIC_INITIATE_LISTS = {
    "MagicInitiate": (CharacterClass.WIZARD, lists.WIZARD),
    "MagicInitiateCleric": (CharacterClass.CLERIC, lists.CLERIC),
    "MagicInitiateDruid": (CharacterClass.DRUID, lists.DRUID),
    "MagicInitiateWizard": (CharacterClass.WIZARD, lists.WIZARD),
}


def _spell_arguments(cls, parameters) -> dict:
    if cls.__name__ not in _MAGIC_INITIATE_LISTS:
        return {}
    character_class, class_list = _MAGIC_INITIATE_LISTS[cls.__name__]
    cantrips = list(class_list[0])
    arguments: dict[str, object] = {
        "cantrip_1": cantrips[0],
        "cantrip_2": cantrips[-1],
        "spell": list(class_list[1])[0],
    }
    if "character_class" in parameters:
        arguments["character_class"] = character_class
    return arguments


# A list parameter's length is a rule of the feature (three skills, two
# damage types), which its type can't tell either; nor can a damage type
# passed as its plain name.
_LIST_ARGUMENTS = {
    "AbilityScoreImprovement": {"bonuses": [(Ability.STRENGTH, 2)]},
    "BoonOfEnergyResistance": {"damage_types": [DamageType.COLD, DamageType.FIRE]},
    "ChangelingInstincts": {"skills": [Skill.DECEPTION, Skill.INSIGHT]},
    "FiendishResistance": {"damage_type": DamageType.FIRE.value},
    "Crafter": {"artisans_tools": ["Carpenter", "Smith", "Weaver"]},
    "FreeBackgroundAbilityBonus": {
        "bonuses": [(Ability.STRENGTH, 2), (Ability.CONSTITUTION, 1)]
    },
    "FreeBackgroundSkillProficiency": {"skills": [Skill.ARCANA, Skill.HISTORY]},
    "Skilled": {"skills": [Skill.ARCANA, Skill.HISTORY, Skill.NATURE]},
}


def _build_with(cls, damage_type):
    hints = typing.get_type_hints(cls.__init__, include_extras=True)
    parameters = inspect.signature(cls.__init__).parameters
    known = _spell_arguments(cls, parameters) | _LIST_ARGUMENTS.get(cls.__name__, {})
    kwargs = {
        name: known.get(name) or _argument(cls, name, hints.get(name), damage_type)
        for name, parameter in parameters.items()
        if name != "self"
        and parameter.default is inspect.Parameter.empty
        and parameter.kind
        not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)
    }
    return cls(**kwargs)


IMPROVED_FEATS = [
    cls
    for cls in _features()
    if any(
        "get_improved_description" in base.__dict__
        for base in cls.__mro__
        if base is not Feature
    )
]
IMPROVED_STYLES = [
    cls
    for cls in fighting_styles.FIGHTING_STYLES
    if "get_improved_description" in cls.__dict__
]


@pytest.fixture(scope="module")
def character():
    return max(
        (builder().build() for builder in ALL_BUILDS.values()),
        key=lambda c: c.character_level,
    )


def test_feats_and_styles_with_one_are_found():
    assert len(IMPROVED_FEATS) >= 300
    assert len(IMPROVED_STYLES) >= 5


@pytest.mark.parametrize("cls", IMPROVED_FEATS, ids=lambda c: c.__name__)
def test_every_feat_improved_description_renders(cls, character):
    try:
        feature = _build(cls)
    except LookupError as error:
        pytest.skip(str(error))
    improved = feature.get_improved_description(character)
    assert improved, cls.__name__
    assert improved_description_to_html(improved)
    assert feature.get_description(character), cls.__name__


@pytest.mark.parametrize("cls", IMPROVED_STYLES, ids=lambda c: c.__name__)
def test_every_fighting_style_improved_description_renders(cls):
    style = _build(cls)
    improved = style.get_improved_description()
    assert improved, cls.__name__
    assert improved_description_to_html(improved)
    assert style.description()
