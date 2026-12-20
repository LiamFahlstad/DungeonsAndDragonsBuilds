"""A group of spells, as spell classes (Notes/spell-identity-plan.md, §3):
"level 1 Cleric spells", "level 2 Conjuration spells", or a hand-picked set
such as a Circle of the Land table. It replaces the generated enums of
character_content/spells/SpellLists.py (deleted in the plan's step 6), which
listed each spell's name once per group it was in;
character_content/spells/lists.py names the common lists.

    from character_content.spells import lists
    from character_content.spells import spell_classes as Spells

    Spells.Bless in Lists.CLERIC[1]                 # True
    Lists.CLERIC.up_to(3)                           # levels 1 to 3
    Lists.DIVINATION[1] | Lists.ENCHANTMENT[1]      # either one
    SpellList.of_picks(Spells.FireBolt, Spells.Blur, label="arid spell")

A list made by a rule reads each spell's own rules (rules.classes,
rules.level, rules.school), so it can't drift from them, and asking whether
a spell is in it never needs the catalog of every spell. Only iterating a
rule list reads the catalog (ClassSpell.all_classes()).
"""

import types
import typing
from typing import Annotated, Any, Iterable, Iterator, Optional, TypeAlias

import attr

from core.definitions import CharacterClass

from model.content.class_spell import ClassSpell
from model.content.spell_enums import School

# "A spell" wherever code passes one: its class (Notes/spell-identity-plan.md).
SpellClass = type[ClassSpell]

# A spell a player picks for a choice: its class, like any spell. The name
# says what an annotation is for (`Annotated[SpellPick, Lists.CLERIC[1]]`).
SpellPick: TypeAlias = SpellClass


def require_spell_class(spell: SpellClass) -> SpellClass:
    """The spell, unchanged, after checking it is a spell class. Text is a
    TypeError: a name becomes its class only where text enters (a saved
    fight, what a person types), through ClassSpell.named()."""
    if isinstance(spell, type) and issubclass(spell, ClassSpell):
        return spell
    raise TypeError(
        f"A spell is its class, not {spell!r}. "
        "ClassSpell.named(text) turns a name into its class."
    )


_LEVELS = range(10)


def _optional_frozenset(values: Optional[Iterable]) -> Optional[frozenset]:
    return None if values is None else frozenset(values)


@attr.frozen
class SpellList:
    """Spells chosen by what their rules say, or named one by one.

    Each of `classes`, `levels`, `schools` and `picks` is None when it
    doesn't restrict the list, and otherwise the set a spell must be in (on
    any of the `classes`, of any of the `levels`, ...). A set that is empty
    lets no spell in: CLERIC[1][2] is empty, not every spell. `rituals`
    (True or False) keeps only the spells with (or without) the Ritual tag.
    A spell is in the list when it passes every one that isn't None.

    `either` makes a union instead: a spell is in it when it's in any one of
    its lists, and the other fields stay None. `|` builds one.

    `label` names the list in messages and in the Character Creator ("level 1
    Cleric spell"); when it's empty, describe() writes one from the fields."""

    classes: Optional[frozenset[CharacterClass]] = attr.field(
        default=None, converter=_optional_frozenset
    )
    levels: Optional[frozenset[int]] = attr.field(
        default=None, converter=_optional_frozenset
    )
    schools: Optional[frozenset[School]] = attr.field(
        default=None, converter=_optional_frozenset
    )
    picks: Optional[frozenset[SpellClass]] = attr.field(
        default=None, converter=_optional_frozenset
    )
    # True: only spells with the Ritual tag (rules.casting_time.ritual);
    # False: only spells without it; None doesn't restrict.
    rituals: Optional[bool] = None
    label: str = ""
    either: tuple["SpellList", ...] = ()

    def __attrs_post_init__(self) -> None:
        if self.either and not self._is_plain_union():
            raise ValueError(
                "A union (either=...) sets nothing else; narrow its parts instead"
            )
        for level in self.levels or ():
            if level not in _LEVELS:
                raise ValueError(f"Spell level {level} isn't 0-9")
        for spell in self.picks or ():
            if not (isinstance(spell, type) and issubclass(spell, ClassSpell)):
                raise TypeError(f"A pick is a spell class, not {spell!r}")

    def _is_plain_union(self) -> bool:
        return (
            self.classes is None
            and self.levels is None
            and self.schools is None
            and self.picks is None
            and self.rituals is None
        )

    # -- Making lists --------------------------------------------------------

    @classmethod
    def of_class(cls, character_class: CharacterClass) -> "SpellList":
        """Every spell on that class's spell list."""
        return cls(classes={character_class})

    @classmethod
    def of_school(cls, school: School) -> "SpellList":
        """Every spell of that school."""
        return cls(schools={school})

    @classmethod
    def of_picks(cls, *spells: SpellClass, label: str = "") -> "SpellList":
        """Exactly these spells."""
        return cls(picks=spells, label=label)

    def __or__(self, other: "SpellList") -> "SpellList":
        """The spells in either list."""
        return SpellList(either=self._parts() + other._parts())

    def __getitem__(self, level: int) -> "SpellList":
        """The spells of this list at one level: CLERIC[1]; [0] for cantrips."""
        if level not in _LEVELS:
            raise ValueError(f"Spell level {level} isn't 0-9")
        return self._narrowed({level})

    def up_to(self, level: int) -> "SpellList":
        """The spells of this list from level 1 to `level`: no cantrips."""
        if level not in _LEVELS or level == 0:
            raise ValueError(f"up_to() takes a spell level of 1-9, not {level}")
        return self._narrowed(set(range(1, level + 1)))

    def _narrowed(self, levels: set[int]) -> "SpellList":
        if self.either:
            return SpellList(
                either=tuple(part._narrowed(levels) for part in self.either)
            )
        kept = levels if self.levels is None else levels & self.levels
        return attr.evolve(self, levels=kept, label="")

    def _parts(self) -> tuple["SpellList", ...]:
        return self.either if self.either else (self,)

    # -- Reading lists -------------------------------------------------------

    def __contains__(self, spell: SpellClass) -> bool:
        """Whether the spell is in the list, read from its class's own rules.
        Text or an enum member is a TypeError, not a quiet False: turn a name
        into its class with ClassSpell.named() first."""
        if not (isinstance(spell, type) and issubclass(spell, ClassSpell)):
            raise TypeError(
                f"SpellList holds spell classes; got {spell!r}. "
                "ClassSpell.named(text) turns a name into its class."
            )
        if self.either:
            return any(spell in part for part in self.either)
        rules = spell.rules
        return (
            (self.picks is None or spell in self.picks)
            and (self.rituals is None or rules.casting_time.ritual == self.rituals)
            and (self.levels is None or rules.level in self.levels)
            and (self.schools is None or rules.school in self.schools)
            and (
                self.classes is None
                or any(
                    character_class in self.classes for character_class in rules.classes
                )
            )
        )

    def __iter__(self) -> Iterator[SpellClass]:
        """Every spell in the list, by level, then by name. A rule list reads
        the catalog of every spell; a list of picks only its picks."""
        candidates = (
            self.picks
            if self.picks is not None and not self.either
            else ClassSpell.all_classes()
        )
        found = [spell for spell in candidates if spell in self]
        return iter(
            sorted(found, key=lambda spell: (spell.rules.level, spell.rules.name))
        )

    def describe(self) -> str:
        """What a spell in the list is, without an article: "level 1 Cleric
        spell", "Wizard cantrip", "level 1-3 Druid spell"; `label` if set."""
        if self.label:
            return self.label
        if self.either:
            return " or ".join(part.describe() for part in self.either)
        if self.picks is not None:
            names = ", ".join(spell.rules.name for spell in self)
            return f"one of: {names}" if names else "spell from an empty list"
        words = []
        if self.levels is not None and self.levels != {0}:
            words.append(_level_words(self.levels))
        if self.classes is not None:
            words.append(" or ".join(sorted(c.value for c in self.classes)))
        if self.schools is not None:
            words.append(" or ".join(sorted(s.value for s in self.schools)))
        if self.rituals is not None:
            words.append("ritual" if self.rituals else "non-ritual")
        words.append("cantrip" if self.levels == {0} else "spell")
        return " ".join(words)

    def check(self, spell: SpellClass, what: str) -> None:
        """ValueError unless the spell is in the list, naming both: "Fey
        Touched: Wish isn't a level 1 Divination spell or level 1 Enchantment
        spell". `what` says who chose it (a feat, a builder field)."""
        if spell not in self:
            raise ValueError(
                f"{what}: {spell.rules.name} isn't {_with_article(self.describe())}"
            )

    def pick(self, spell: SpellPick, what: str) -> SpellClass:
        """The spell chosen from this list, checked (check()) and returned.
        A feat's __init__ calls it for each spell parameter:
        `spell = FEY_TOUCHED_SPELLS.pick(spell, "Fey Touched")`."""
        spell_class = require_spell_class(spell)
        self.check(spell_class, what)
        return spell_class


# -- Choices -----------------------------------------------------------------


def choice_list(annotation: Any) -> Optional[SpellList]:
    """The SpellList an annotation names, as `Annotated[SpellPick, LIST]`
    (or that `| None`); None for any other annotation."""
    if typing.get_origin(annotation) is Annotated:
        for extra in annotation.__metadata__:
            if isinstance(extra, SpellList):
                return extra
        return None
    for member in typing.get_args(annotation) if _is_union(annotation) else ():
        found = choice_list(member)
        if found is not None:
            return found
    return None


def _is_union(annotation: Any) -> bool:
    return isinstance(annotation, types.UnionType) or (
        typing.get_origin(annotation) is typing.Union
    )


_CHOICE_FIELDS: dict[type, tuple[tuple[str, SpellList], ...]] = {}


def _choice_fields(cls: type) -> tuple[tuple[str, SpellList], ...]:
    """(field name, list) for each attrs field of cls that is a spell
    choice, read once per class."""
    found = _CHOICE_FIELDS.get(cls)
    if found is None:
        hints = typing.get_type_hints(cls, include_extras=True)
        found = tuple(
            (field.name, spell_list)
            for field in attr.fields(cls)
            if (spell_list := choice_list(hints.get(field.name))) is not None
        )
        _CHOICE_FIELDS[cls] = found
    return found


class SpellChoices:
    """For an attrs class whose fields are spell choices, written
    `spell_1: Annotated[SpellPick, Lists.CLERIC[1]]`: once it's made, each
    such field is checked against its list (a ValueError names the class,
    the field, the spell and the list). A field that is None is left alone.
    A subclass with its own __attrs_post_init__ calls
    super().__attrs_post_init__()."""

    def __attrs_post_init__(self) -> None:
        cls = type(self)
        for name, spell_list in _choice_fields(cls):
            value = getattr(self, name)
            if value is not None:
                spell_list.pick(value, f"{cls.__name__}.{name}")


def _level_words(levels: frozenset[int]) -> str:
    """ "level 3", "level 1-3", "level 1, 3 or 5"; "no level" when empty."""
    ordered = sorted(levels)
    if not ordered:
        return "no level"
    if len(ordered) == 1:
        return f"level {ordered[0]}"
    if ordered == list(range(ordered[0], ordered[-1] + 1)):
        return f"level {ordered[0]}-{ordered[-1]}"
    return "level " + ", ".join(map(str, ordered[:-1])) + f" or {ordered[-1]}"


def _with_article(description: str) -> str:
    if description.startswith("one of"):
        return description
    article = "an" if description[:1].lower() in "aeiou" else "a"
    return f"{article} {description}"
