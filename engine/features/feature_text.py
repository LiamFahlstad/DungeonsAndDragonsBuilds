"""Improved descriptions: a feature's rules restructured for reading at a
glance - short paragraphs, label/value facts, tables and named options -
instead of the source's wall of prose.

An improved description is not a summary: it keeps every rule of the
source text, just laid out so the numbers and choices can be found without
rereading.
Guidelines:

- Lead with one or two sentences saying what the feature is for.
- Put the numbers a player looks up mid-session in Facts, written as
  formulas ("8 + Wisdom modifier + Proficiency Bonus"), never as today's
  values: the sheet is printed once and kept as the character levels up.
  dc_formula() writes a save DC this way.
- Give each choice the feature offers its own Option (Divine Spark, Turn
  Undead), opening with Action, Range and Target rows, then what it does.
- Use a Table when an option has parallel outcomes (heal or harm; a failed
  or a successful save), and a LevelTrack for counts that change with level
  (prepared spells, cantrips).
- Don't repeat what the card already shows: use boxes and dice tracks have
  their own panel.
- A companion's or form's stat block goes in a StatBlock, the one block
  allowed to show today's numbers (next to their formulas, as a stat block
  does).

The source text stays in Feature.get_description(): it's what the
improved version is checked against, and run_character_creator.py
--source-text prints it instead.

A feature whose source text has stat blocks returns their creatures from
Feature.stat_blocks() too: get_description() stays plain text, and the sheet
draws the stat blocks after it.

This module only holds the structure; presentation/feature_cards.py renders
it.

Spells use the same blocks, in each spell class's improved_description
(character_content/spells/spell_classes); see
character_content/spells/IMPROVED_DESCRIPTIONS.md.
"""

from dataclasses import dataclass, field

from rules.abilities import Ability
from rules.numbers import MAX_LEVEL, SAVE_DC_BASE
from engine.creatures.combatants import ExtendedCombatantData


@dataclass(frozen=True)
class Paragraph:
    """A short paragraph of prose."""

    text: str


@dataclass(frozen=True)
class Facts:
    """Label/value rows, e.g. ("Save DC", "13 = 8 + Wisdom +3 + ...")."""

    rows: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class Table:
    """A table with a header row."""

    columns: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]

    def __post_init__(self):
        for row in self.rows:
            if len(row) != len(self.columns):
                raise ValueError(
                    f"Table row {row} has {len(row)} cells but there are "
                    f"{len(self.columns)} columns"
                )


@dataclass(frozen=True)
class LevelTrack:
    """Numbers that change with class level, as a compact grid: one narrow
    column per level across the top, one row per series (e.g. Cantrips,
    Prepared spells), and a run of levels sharing a value merged into one
    wide cell. Three rows instead of a level-per-row Table's twenty.

    Each series has one value per level, from first_level on."""

    level_label: str
    series: tuple[tuple[str, tuple[str, ...]], ...]
    first_level: int = 1

    def __post_init__(self):
        lengths = {len(values) for _, values in self.series}
        if len(lengths) > 1:
            raise ValueError(
                f"LevelTrack series cover different level ranges: {self.series!r}"
            )

    @property
    def levels(self) -> range:
        count = len(self.series[0][1]) if self.series else 0
        return range(self.first_level, self.first_level + count)


@dataclass(frozen=True)
class Option:
    """One named choice or sub-effect of a feature (e.g. Divine Spark): a
    box headed by its name, holding its own blocks - usually Facts that open
    with Action, Range and Target rows."""

    name: str
    blocks: tuple["Block", ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class StatBlock:
    """A creature's stat block (a companion, a Wild Shape form): the
    creature itself, which the sheet draws. Unlike the other blocks it shows
    the creature at the character's current level, beside the formulas, as
    the source text's stat blocks do.

    retain_mental_abilities is True for a Wild Shape form: the druid keeps
    their own creature type, Hit Points, Intelligence, Wisdom and Charisma
    and more, so the sheet writes those as rules ("yours") instead of the
    beast's numbers. temp_hp_text is a "Temporary Hit Points" row, when the
    form gives some ("+ Druid level")."""

    creature: ExtendedCombatantData
    retain_mental_abilities: bool = False
    temp_hp_text: str | None = None


Block = Paragraph | Facts | Table | LevelTrack | Option | StatBlock


def dc_formula(ability: Ability) -> str:
    """A save DC as its formula: "8 + Wisdom modifier + Proficiency Bonus"."""
    return f"{SAVE_DC_BASE} + {ability.value} modifier + Proficiency Bonus"


def compress_level_progression(
    level_to_value: dict, max_level: int = MAX_LEVEL
) -> list[tuple[str, str]]:
    """Collapse a level->value mapping into compact (level range, value)
    pairs, merging consecutive levels that share the same value into one
    range - e.g. {1: "1d6", 2: "1d6", 3: "1d6", 4: "1d6", 5: "1d8", ...}
    becomes [("1-4", "1d6"), ("5-...", "1d8"), ...]. Used to show a
    feature's full level progression (e.g. a martial arts die stepping up)
    in a compact strip rather than one row per level.
    """
    levels = sorted(level for level in level_to_value if 1 <= level <= max_level)
    ranges: list[list] = []
    for level in levels:
        value = str(level_to_value[level])
        if ranges and ranges[-1][2] == value and ranges[-1][1] == level - 1:
            ranges[-1][1] = level
        else:
            ranges.append([level, level, value])
    return [
        (str(start) if start == end else f"{start}-{end}", value)
        for start, end, value in ranges
    ]
