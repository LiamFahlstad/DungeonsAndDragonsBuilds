"""Each class and subclass built to level 20 with the Character Creator's
default choices, to read what its level builders grant: the features
(tests/content/classes/test_granted_features.py, the class handouts) and,
from the same build, the spells (explicit-over-implicit plan, Step 8).

The defaults are the Creator's (character_creator/ui.py makes the same picks
as expressions in its widgets), made here as values and without Qt. The
Creator's lists of what a class pick offers (its CHOICES) live above this
layer, so each caller passes them in."""

import enum
import inspect
import types
import typing
from collections.abc import Mapping, Sequence
from typing import Any, Optional

import attr

from content.classes import class_proficiencies
from content.classes.bard.subclasses import bard_moon
from content.classes.catalog import class_entry
from content.classes.class_builder import (
    AppliedLevelFeatures,
    BaseClassLevelFeatures,
    ClassEntry,
    LevelFeatures,
    MulticlassBuilder,
    SubclassEntry,
)
from content.classes.cleric import cleric, cleric_features
from content.classes.cleric.subclasses import cleric_knowledge
from content.classes.druid import druid, druid_features
from content.classes.paladin.subclasses import paladin_genies
from content.classes.ranger.subclasses import ranger_fey_wanderer, ranger_hunter
from content.classes.wizard.subclasses import wizard_enchanter
from content.feats import fighting_styles
from engine.character.character_sources import CharacterSources
from engine.character.feature_grants import FeatureGrant
from engine.features.feature import Feature
from engine.records.grant_stamp import GrantKind
from engine.spells.spell_list import SpellList, SpellPick, choice_list
from rules.abilities import Ability, Skill
from rules.numbers import MAX_LEVEL

# What a class pick offers, by the base class a parameter is annotated with:
# the Creator's CHOICES (character_creator/registry.py).
Choices = Mapping[type, Sequence[type]]

# The picks for parameters whose annotation allows more than the class
# accepts: the allowed skills or abilities are checked in code, so the first
# member would be refused. The Creator finds the skill pools by reading the
# source (Registry.skill_pool_hints). Explicit-over-implicit plan, Step 8,
# puts each pool in its annotation; then these go.
_PICKS: Mapping[tuple[type, str], object] = {
    (bard_moon.BardMoonLevel3, "skill_proficiency"): Skill.ANIMAL_HANDLING,
    (
        cleric_knowledge.ClericKnowledgeLevel3,
        "skill_proficiency_and_expertise_1",
    ): cleric_knowledge.BlessingsOfKnowledge.SKILL_POOL[0],
    (
        cleric_knowledge.ClericKnowledgeLevel3,
        "skill_proficiency_and_expertise_2",
    ): cleric_knowledge.BlessingsOfKnowledge.SKILL_POOL[1],
    (
        wizard_enchanter.WizardEnchanterLevel3,
        "skill",
    ): wizard_enchanter.EnchantingConversationalist.SKILL_POOL[0],
    (
        paladin_genies.PaladinGeniesLevel3,
        "skill",
    ): paladin_genies.GeniesSplendor.VALID_SKILLS[0],
    (
        ranger_fey_wanderer.RangerFeyWandererLevel3,
        "skill",
    ): ranger_fey_wanderer.OtherworldlyGlamour.VALID_SKILLS[0],
    (fighting_styles.ArcaneWarrior, "spellcasting_ability"): Ability.INTELLIGENCE,
}


class DefaultChoices:
    """Makes a level's (or a picked class's) required parameters with the
    Creator's defaults, one build at a time, so repeated choices get
    distinct picks as they do in the Creator:

    - a spell: the first of its list not picked yet;
    - an enum member: the first not picked yet, a Skill from the class's
      skill list first;
    - a class pick (a feat, a maneuver, a weapon): the first of its choices
      by name, made the same way;
    - a pick between classes (`DivineStrikeChoice | ...`), which the Creator
      leaves for the player to type: the first;
    - a number: the level for a `*_level` parameter, else 0; a list or dict:
      empty, except one +2 in an ability bonus list; `X | None`: None.

    Parameters with a default keep it."""

    def __init__(self, choices: Choices, preferred_skills: Sequence[Skill]):
        self._choices = choices
        self._preferred_skills = tuple(preferred_skills)
        # Spell class names and enum member names handed out so far.
        self._used: set[str] = set()

    def make(self, cls: type, level: int) -> Any:
        """`cls` with every required parameter given its default."""
        hints = typing.get_type_hints(cls.__init__, include_extras=True)
        arguments = {}
        for name, parameter in inspect.signature(cls).parameters.items():
            if parameter.default is not inspect.Parameter.empty or parameter.kind in (
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD,
            ):
                continue
            if (cls, name) in _PICKS:
                arguments[name] = _PICKS[(cls, name)]
            else:
                arguments[name] = self._value(hints[name], name, level)
        return cls(**arguments)

    def _value(self, annotation: Any, name: str, level: int) -> Any:
        spell_list = choice_list(annotation)
        if spell_list is not None:
            return self._spell(spell_list)
        if _is_union(annotation):
            return self._union_value(typing.get_args(annotation), level)
        if inspect.isclass(annotation):
            return self._class_value(annotation, name, level)
        origin = typing.get_origin(annotation)
        if origin is list:
            if typing.get_args(annotation) == (tuple[Ability, int],):
                return [(Ability.STRENGTH, 2)]
            return []
        if origin is dict:
            return {}
        raise TypeError(f"No default for a parameter {name}: {annotation!r}.")

    def _union_value(self, members: tuple[Any, ...], level: int) -> Any:
        if type(None) in members:
            return None
        if all(inspect.isclass(member) for member in members):
            if all(issubclass(member, enum.Enum) for member in members):
                return self._member(members)
            return self.make(members[0], level)
        raise TypeError(f"No default for a pick between {members!r}.")

    def _class_value(self, cls: type, name: str, level: int) -> Any:
        if issubclass(cls, enum.Enum):
            return self._member((cls,))
        if cls is bool:
            return False
        if cls is int:
            return level if name.endswith("_level") else 0
        if cls is float:
            return 0.0
        if cls is str:
            return ""
        if cls is list:
            return []
        if cls not in self._choices:
            raise TypeError(
                f"No choices for a parameter {name}: {cls.__name__}. Add its "
                f"list to CHOICES in character_creator/registry.py."
            )
        first = min(self._choices[cls], key=lambda choice: choice.__name__)
        return self.make(first, level)

    def _spell(self, spell_list: SpellList) -> SpellPick:
        spells = list(spell_list)
        for spell in spells:
            if spell.__name__ not in self._used:
                self._used.add(spell.__name__)
                return spell
        return spells[0]

    def _member(self, enum_classes: Sequence[type[enum.Enum]]) -> enum.Enum:
        members = [member for enum_class in enum_classes for member in enum_class]
        members.sort(key=self._preference)
        for member in members:
            if member.name not in self._used:
                self._used.add(member.name)
                return member
        return members[0]

    def _preference(self, member: enum.Enum) -> int:
        """A Skill from the class's skill list comes first, in its order."""
        if member in self._preferred_skills:
            return self._preferred_skills.index(member)  # type: ignore[arg-type]
        return len(self._preferred_skills)


def _is_union(annotation: Any) -> bool:
    return isinstance(annotation, types.UnionType) or (
        typing.get_origin(annotation) is typing.Union
    )


@attr.frozen
class DefaultBuild:
    """A class or subclass built to level 20 with the Creator's defaults. A
    subclass is built on its class, so `sources` holds both; what the entry
    itself grants is stamped with its kind."""

    entry: ClassEntry | SubclassEntry
    sources: CharacterSources

    @property
    def kind(self) -> GrantKind:
        if isinstance(self.entry, SubclassEntry):
            return GrantKind.SUBCLASS
        return GrantKind.CLASS

    def feature_grants(self) -> tuple[FeatureGrant, ...]:
        """The features the entry grants, each stamped with its level. A
        class's include what its builder grants at level 1 besides its
        levels (SpellSlots, MulticlassProficiencies)."""
        return tuple(
            grant
            for grant in self.sources.feature_grants
            if grant.stamp.kind is self.kind
        )

    def features(self) -> tuple[type[Feature], ...]:
        """The Feature classes the entry grants, each once, in grant order."""
        return tuple(
            dict.fromkeys(type(grant.feature) for grant in self.feature_grants())
        )


def build_with_defaults(
    entry: ClassEntry | SubclassEntry, choices: Choices
) -> DefaultBuild:
    """`entry` (a subclass on its class) built to level 20, every level made
    with the Creator's defaults."""
    character_class = entry.character_class
    defaults = DefaultChoices(
        choices,
        preferred_skills=class_proficiencies.CLASS_SKILL_CHOICES[character_class][0],
    )
    class_levels = _levels(class_entry(character_class), defaults)
    subclass: Optional[SubclassEntry] = None
    subclass_levels: dict[int, LevelFeatures] = {}
    if isinstance(entry, SubclassEntry):
        subclass = entry
        subclass_levels = _levels(entry, defaults)
    args = defaults.make((subclass or class_entry(character_class)).args_class, 1)
    builder = MulticlassBuilder(
        base_class=character_class,
        base_class_level_features=BaseClassLevelFeatures(class_levels, subclass_levels),
        base_class_level=MAX_LEVEL,
        subclass=subclass.subclass.value if subclass else "",
        caster_type=args.caster_type,
    )
    sources = builder.create(CharacterSources(), AppliedLevelFeatures())
    return DefaultBuild(entry, sources)


def _levels(
    entry: ClassEntry | SubclassEntry, defaults: DefaultChoices
) -> dict[int, LevelFeatures]:
    return {
        level: defaults.make(level_class, level)
        for level, level_class in sorted(entry.levels.items())
    }


@attr.frozen
class Pick:
    """A pick between classes in a level (`divine_order: A | B`) whose
    other member grants the feature, so the default build doesn't."""

    level_class: type[LevelFeatures]
    field: str
    choice: type


# The features only a pick between classes grants. A class pick from a list
# (a maneuver, an arcane shot) is read from the field's annotation and the
# Creator's CHOICES instead.
CHOSEN: dict[type[Feature], Pick] = {
    cleric_features.DivineOrderThaumaturge: Pick(
        cleric.ClericLevel1, "divine_order", cleric.DivineOrderThaumaturgeChoice
    ),
    cleric_features.PotentSpellcasting: Pick(
        cleric.ClericLevel7, "blessed_strikes", cleric.ClericPotentSpellcastingChoice
    ),
    druid_features.PrimalStrike: Pick(
        druid.DruidLevel7, "elemental_fury", druid.PrimalStrikeChoice
    ),
    ranger_hunter.HordeBreaker: Pick(
        ranger_hunter.RangerHunterLevel3,
        "hunters_prey",
        ranger_hunter.HordeBreakerChoice,
    ),
    ranger_hunter.MultiattackDefense: Pick(
        ranger_hunter.RangerHunterLevel7,
        "defensive_tactics",
        ranger_hunter.MultiattackDefenseChoice,
    ),
}
