"""A spell written as a Python class, the way a Feature is: its rules as a
SpellRules record, and what it does as methods (combat_effects(),
improved_description, summons()). SpellFactory uses the class of a spell's
name instead of its JSON record; a spell without a class still comes from
the JSON (DataSpell). See Notes/combat-effects-plan/, "Spells as classes".

    class Fireball(ClassSpell):
        rules = SpellRules(
            name="Fireball",
            level=3,
            school=School.EVOCATION,
            classes=(CharacterClass.SORCERER, CharacterClass.WIZARD),
            casting_time=CastingTime(CastingTimeType.ACTION),
            range=Range(RangeType.FOOT, 150),
            components=Components(
                verbal=True, somatic=True, material="a ball of bat guano and sulfur"
            ),
            duration=Duration(DurationType.INSTANTANEOUS),
            source="Player's Handbook",
            usage_tags=("damage",),
            description="A bright streak flashes from you ...",
        )

        def combat_effects(self, character=None) -> list[CombatEffect]:
            return [CombatEffect(roll=EffectRoll.SAVE, save_ability=Ability.DEXTERITY, ...)]

What has a fixed set of values is an enum (the school, the classes), and
the casting time, range, components and duration are the dataclasses of
spell_fields.py, which write the card's text back in the 2024 wording.

character_content/spells/spell_class_converter.py writes such a class from a
spell's scraped JSON record; from then on the class is the spell's one
source, edited by hand.
"""

import difflib
import hashlib
import json
from dataclasses import dataclass
from typing import Callable, ClassVar, Optional

from core.definitions import CharacterClass
from model.content.combat_area import CombatArea
from model.content.feature_tags import FeatureTarget, UsageTag
from model.content.spell_enums import School
from model.content.spell import Spell
from model.content.spell_fields import CastingTime, Components, Duration, Range


@dataclass(frozen=True)
class SpellRules:
    """What a spell's card and the rules say about it, as the spell sources
    record it (spells_<source>.json): the fields every spell has, plus the
    sheet's usage_tags and target, written in the class."""

    name: str
    level: int
    school: School
    classes: tuple[CharacterClass, ...]
    casting_time: CastingTime
    range: Range
    components: Components
    duration: Duration
    source: str
    description: str
    usage_tags: tuple[UsageTag, ...] = ()
    target: Optional[FeatureTarget] = None
    # What the card shows in brackets after the school: Wildemount's
    # "Dunamancy" or "Dunamancy:Graviturgy" (Evocation (Dunamancy:Graviturgy)).
    school_note: str = ""
    # Its area of effect on the battle map, and what that does while it
    # lasts (model/content/combat_area.py); None for a spell without one. A
    # row of combat_effects() whose area differs says its own.
    area: Optional[CombatArea] = None

    def __post_init__(self):
        if self.area is not None and not isinstance(self.area, CombatArea):
            raise ValueError(f"{self.name}: area is a CombatArea, not {self.area!r}")
        if not self.name.strip():
            raise ValueError("A spell needs a name")
        if not 0 <= self.level <= 9:
            raise ValueError(f"{self.name}: level {self.level} isn't 0-9")
        if self.school_note != self.school_note.strip() or any(
            bracket in self.school_note for bracket in "()"
        ):
            raise ValueError(
                f"{self.name}: school_note {self.school_note!r} is the text "
                "inside the brackets"
            )


@dataclass(frozen=True)
class RecordStamp:
    """Which scraped record a class was written from: the source file's name
    (spells_dnd2024.json) and a hash of the record as that file has it. A
    re-scrape that changes the record changes the hash, and
    tests/content/spells/test_classes.py lists the class for a person to merge (the
    class keeps the text it was converted from; see SpellClassConverter
    --drift and --accept)."""

    source: str
    sha1: str

    @classmethod
    def of(cls, source: str, record: dict) -> "RecordStamp":
        text = json.dumps(record, sort_keys=True, ensure_ascii=False)
        digest = hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]
        return cls(source, digest)


class UnknownSpell(LookupError):
    """ClassSpell.named() was given a name no spell class has."""

    def __init__(self, name: str):
        self.name = name
        close = difflib.get_close_matches(name, list(_by_name()), n=3, cutoff=0.6)
        hint = f" Did you mean: {', '.join(close)}?" if close else ""
        super().__init__(f"No spell class is called {name!r}.{hint}")


SpellCatalog = Callable[[], dict[str, type["ClassSpell"]]]

# Reads every spell class by its spell's name. The classes are content
# (character_content/spells/spell_classes), which Model may not import, so
# content installs the catalog when it loads (install_catalog()).
_catalog: Optional[SpellCatalog] = None


def install_catalog(catalog: SpellCatalog) -> None:
    """Set what ClassSpell.named(), find() and all_classes() read: a function
    giving every spell class by its spell's name. A function, not the dict,
    so the content side can load the classes when first asked for."""
    global _catalog
    _catalog = catalog


def _by_name() -> dict[str, type["ClassSpell"]]:
    if _catalog is None:
        raise RuntimeError(
            "No spell catalog is installed: import "
            "character_content.spells.spell_factory, which installs the spell "
            "classes of character_content/spells/spell_classes"
        )
    return _catalog()


class ClassSpell(Spell):
    """A spell defined by a class (see the module docstring). Subclasses set
    `rules`, and override combat_effects(), improved_description and
    summons() as the spell needs; what they don't override is the Spell
    default (nothing described, the source text, no summons).

    `converted_from` is the scraped record the class was written from, or
    None for a spell that has no record (homebrew)."""

    rules: ClassVar[SpellRules]
    converted_from: ClassVar[Optional[RecordStamp]] = None

    # -- Finding a spell's class -------------------------------------------
    # In code, import the class itself (from character_content.spells.
    # SpellClasses import Fireball). These are for a name that is text: a
    # build's grant, the UI, a saved fight.

    @staticmethod
    def find(name: str) -> Optional[type["ClassSpell"]]:
        """The class of the spell called `name`, or None if it has none."""
        return _by_name().get(name)

    @staticmethod
    def named(name: str) -> type["ClassSpell"]:
        """The class of the spell called `name`. Raises UnknownSpell, naming
        the closest spells, if there is none: ClassSpell.named("Firebal")."""
        found = _by_name().get(name)
        if found is None:
            raise UnknownSpell(name)
        return found

    @staticmethod
    def all_classes() -> list[type["ClassSpell"]]:
        """Every spell's class, by level, then as its module lists them."""
        return list(_by_name().values())

    @property
    def name(self) -> str:
        return self.rules.name

    @property
    def level(self) -> int:
        return self.rules.level

    @property
    def school(self) -> str:
        if self.rules.school_note:
            return f"{self.rules.school.value} ({self.rules.school_note})"
        return self.rules.school.value

    @property
    def school_enum(self) -> School:
        return self.rules.school

    @property
    def classes(self) -> list[str]:
        return [character_class.value for character_class in self.rules.classes]

    @property
    def casting_time(self) -> str:
        return self.rules.casting_time.text

    @property
    def casting_time_spec(self) -> CastingTime:
        return self.rules.casting_time

    @property
    def range(self) -> str:
        return self.rules.range.text

    @property
    def range_spec(self) -> Range:
        return self.rules.range

    @property
    def components(self) -> str:
        return self.rules.components.text

    @property
    def components_spec(self) -> Components:
        return self.rules.components

    @property
    def duration(self) -> str:
        return self.rules.duration.text

    @property
    def duration_spec(self) -> Duration:
        return self.rules.duration

    @property
    def description(self) -> str:
        return self.rules.description

    @property
    def source(self) -> str:
        return self.rules.source

    @property
    def usage_tags(self) -> list[str]:
        return list(self.rules.usage_tags)

    @property
    def target(self) -> Optional[FeatureTarget]:
        return self.rules.target

    @property
    def combat_area(self) -> Optional[CombatArea]:
        return self.rules.area
