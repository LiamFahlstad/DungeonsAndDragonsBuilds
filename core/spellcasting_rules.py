"""Spell slot tables and the multiclass caster-level rule.

Plain rules data with no dependency on features or stat blocks, so the stat
block can work out slots on read from whichever casters have been registered
(Character.register_caster) - in any order.
"""

from enum import Enum
from typing import Mapping, NamedTuple

import core.definitions as Definitions
from core.definitions import Ability, CharacterClass
from core.rules import MAX_LEVEL, MIN_LEVEL


class CasterType(Enum):
    FULL_CASTER = 1
    HALF_CASTER = 2
    WARLOCK_CASTER = 3
    THIRD_CASTER = 4


# The ability each class casts its spells with. Fighter, Monk and Rogue cast
# only through a subclass (Eldritch Knight, Warrior of Mystic Arts, Arcane
# Trickster), which supplies the caster type; their ability is still the
# class's.
CLASS_SPELLCASTING_ABILITY: Mapping[CharacterClass, Ability] = {
    CharacterClass.ARTIFICER: Ability.INTELLIGENCE,
    CharacterClass.BARD: Ability.CHARISMA,
    CharacterClass.CLERIC: Ability.WISDOM,
    CharacterClass.DRUID: Ability.WISDOM,
    CharacterClass.FIGHTER: Ability.INTELLIGENCE,
    CharacterClass.MONK: Ability.WISDOM,
    CharacterClass.PALADIN: Ability.CHARISMA,
    CharacterClass.RANGER: Ability.WISDOM,
    CharacterClass.ROGUE: Ability.INTELLIGENCE,
    CharacterClass.SORCERER: Ability.CHARISMA,
    CharacterClass.WARLOCK: Ability.CHARISMA,
    CharacterClass.WIZARD: Ability.INTELLIGENCE,
}

# How each spellcasting class's levels count for spell slots. A class missing
# here casts only through a subclass that passes its own caster type.
CLASS_CASTER_TYPES: Mapping[CharacterClass, CasterType] = {
    CharacterClass.ARTIFICER: CasterType.HALF_CASTER,
    CharacterClass.BARD: CasterType.FULL_CASTER,
    CharacterClass.CLERIC: CasterType.FULL_CASTER,
    CharacterClass.DRUID: CasterType.FULL_CASTER,
    CharacterClass.PALADIN: CasterType.HALF_CASTER,
    CharacterClass.RANGER: CasterType.HALF_CASTER,
    CharacterClass.SORCERER: CasterType.FULL_CASTER,
    CharacterClass.WARLOCK: CasterType.WARLOCK_CASTER,
    CharacterClass.WIZARD: CasterType.FULL_CASTER,
}


_FULL_CASTER_SLOTS = [
    [2, 0, 0, 0, 0, 0, 0, 0, 0],  # level 1
    [3, 0, 0, 0, 0, 0, 0, 0, 0],  # level 2
    [4, 2, 0, 0, 0, 0, 0, 0, 0],  # level 3
    [4, 3, 0, 0, 0, 0, 0, 0, 0],  # level 4
    [4, 3, 2, 0, 0, 0, 0, 0, 0],  # level 5
    [4, 3, 3, 0, 0, 0, 0, 0, 0],  # level 6
    [4, 3, 3, 1, 0, 0, 0, 0, 0],  # level 7
    [4, 3, 3, 2, 0, 0, 0, 0, 0],  # level 8
    [4, 3, 3, 3, 1, 0, 0, 0, 0],  # level 9
    [4, 3, 3, 3, 2, 0, 0, 0, 0],  # level 10
    [4, 3, 3, 3, 2, 1, 0, 0, 0],  # level 11
    [4, 3, 3, 3, 2, 1, 0, 0, 0],  # level 12
    [4, 3, 3, 3, 2, 1, 1, 0, 0],  # level 13
    [4, 3, 3, 3, 2, 1, 1, 0, 0],  # level 14
    [4, 3, 3, 3, 2, 1, 1, 1, 0],  # level 15
    [4, 3, 3, 3, 2, 1, 1, 1, 0],  # level 16
    [4, 3, 3, 3, 2, 1, 1, 1, 1],  # level 17
    [4, 3, 3, 3, 3, 1, 1, 1, 1],  # level 18
    [4, 3, 3, 3, 3, 2, 1, 1, 1],  # level 19
    [4, 3, 3, 3, 3, 2, 2, 1, 1],  # level 20
]

_WARLOCK_SLOTS = [
    [1, 0, 0, 0, 0, 0, 0, 0, 0],  # level 1
    [2, 0, 0, 0, 0, 0, 0, 0, 0],  # level 2
    [0, 2, 0, 0, 0, 0, 0, 0, 0],  # level 3
    [0, 2, 0, 0, 0, 0, 0, 0, 0],  # level 4
    [0, 0, 2, 0, 0, 0, 0, 0, 0],  # level 5
    [0, 0, 2, 0, 0, 0, 0, 0, 0],  # level 6
    [0, 0, 0, 2, 0, 0, 0, 0, 0],  # level 7
    [0, 0, 0, 2, 0, 0, 0, 0, 0],  # level 8
    [0, 0, 0, 0, 2, 0, 0, 0, 0],  # level 9
    [0, 0, 0, 0, 2, 0, 0, 0, 0],  # level 10
    [0, 0, 0, 0, 3, 0, 0, 0, 0],  # level 11
    [0, 0, 0, 0, 3, 0, 0, 0, 0],  # level 12
    [0, 0, 0, 0, 3, 0, 0, 0, 0],  # level 13
    [0, 0, 0, 0, 3, 0, 0, 0, 0],  # level 14
    [0, 0, 0, 0, 3, 0, 0, 0, 0],  # level 15
    [0, 0, 0, 0, 3, 0, 0, 0, 0],  # level 16
    [0, 0, 0, 0, 4, 0, 0, 0, 0],  # level 17
    [0, 0, 0, 0, 4, 0, 0, 0, 0],  # level 18
    [0, 0, 0, 0, 4, 0, 0, 0, 0],  # level 19
    [0, 0, 0, 0, 4, 0, 0, 0, 0],  # level 20
]

_THIRD_CASTER_SLOTS = [
    [0, 0, 0, 0, 0, 0, 0, 0, 0],  # level 1
    [0, 0, 0, 0, 0, 0, 0, 0, 0],  # level 2
    [2, 0, 0, 0, 0, 0, 0, 0, 0],  # level 3
    [3, 0, 0, 0, 0, 0, 0, 0, 0],  # level 4
    [3, 0, 0, 0, 0, 0, 0, 0, 0],  # level 5
    [3, 0, 0, 0, 0, 0, 0, 0, 0],  # level 6
    [4, 2, 0, 0, 0, 0, 0, 0, 0],  # level 7
    [4, 2, 0, 0, 0, 0, 0, 0, 0],  # level 8
    [4, 2, 0, 0, 0, 0, 0, 0, 0],  # level 9
    [4, 3, 0, 0, 0, 0, 0, 0, 0],  # level 10
    [4, 3, 0, 0, 0, 0, 0, 0, 0],  # level 11
    [4, 3, 0, 0, 0, 0, 0, 0, 0],  # level 12
    [4, 3, 2, 0, 0, 0, 0, 0, 0],  # level 13
    [4, 3, 2, 0, 0, 0, 0, 0, 0],  # level 14
    [4, 3, 2, 0, 0, 0, 0, 0, 0],  # level 15
    [4, 3, 3, 0, 0, 0, 0, 0, 0],  # level 16
    [4, 3, 3, 0, 0, 0, 0, 0, 0],  # level 17
    [4, 3, 3, 0, 0, 0, 0, 0, 0],  # level 18
    [4, 3, 3, 1, 0, 0, 0, 0, 0],  # level 19
    [4, 3, 3, 1, 0, 0, 0, 0, 0],  # level 20
]


def _row(table: list[list[int]], level: int) -> list[int]:
    """The slot counts of `table` at class `level`: none at level 0 (a caster
    with no levels in that class yet), and an error outside 0..MAX_LEVEL
    rather than a wrapped-around row."""
    if level == 0:
        return [0] * len(table[0])
    if not MIN_LEVEL <= level <= MAX_LEVEL:
        raise ValueError(f"Level must be between 0 and {MAX_LEVEL}, not {level}")
    return table[level - 1]


def half_caster_level(level: int) -> int:
    """A half caster's level on the full-caster slot table.

    2024 PHB multiclassing: "half your levels (round up) in Paladin and
    Ranger" - the same ceiling division that reproduces the single-class
    half-caster table. (Artificer has always rounded up.) The 2014 PHB
    rounded Paladin/Ranger down; the base classes here follow 2024."""
    return (level + 1) // 2


def get_spell_slots_for_level(level: int, caster_type: CasterType) -> list[int]:
    if not MIN_LEVEL <= level <= MAX_LEVEL:
        raise ValueError(f"Level must be between {MIN_LEVEL} and {MAX_LEVEL}")

    if caster_type == CasterType.WARLOCK_CASTER:
        return _row(_WARLOCK_SLOTS, level)

    if caster_type == CasterType.THIRD_CASTER:
        return _row(_THIRD_CASTER_SLOTS, level)

    if caster_type == CasterType.HALF_CASTER:
        level = half_caster_level(level)

    return _row(_FULL_CASTER_SLOTS, level)


def _compute_effective_caster_level(
    casters: Mapping[CharacterClass, CasterType],
    level_per_class: Mapping[Definitions.CharacterClass, int],
) -> int:
    """The multiclass caster level of every non-Warlock class in `casters`."""
    total = 0
    for cls, ct in casters.items():
        level = level_per_class.get(cls, 0)
        if ct == CasterType.FULL_CASTER:
            total += level
        elif ct == CasterType.HALF_CASTER:
            total += half_caster_level(level)
        elif ct == CasterType.THIRD_CASTER:
            total += level // 3
    return total


class SlotTable(NamedTuple):
    """A character's slots, each keyed by spell level."""

    # The shared spell slots of every non-Warlock caster class.
    spell_slots: dict[int, int]
    # Warlock Pact Magic slots, kept apart from the shared slots.
    pact_magic_slots: dict[int, int]


def calculate_spell_slots(
    casters: Mapping[CharacterClass, CasterType],
    level_per_class: Mapping[Definitions.CharacterClass, int],
) -> SlotTable:
    """The slots of a character with `casters` at `level_per_class`. A caster
    class with no levels yet (not in `level_per_class`, or at 0) counts as no
    caster at all."""

    def by_spell_level(counts: list[int]) -> dict[int, int]:
        return {i + 1: count for i, count in enumerate(counts) if count > 0}

    for cls in casters:
        level = level_per_class.get(cls, 0)
        if not 0 <= level <= MAX_LEVEL:
            raise ValueError(
                f"{cls.value} level must be between 0 and {MAX_LEVEL}, not {level}"
            )
    active_casters = {
        cls: ct for cls, ct in casters.items() if level_per_class.get(cls, 0) > 0
    }

    pact_magic_slots: dict[int, int] = {}
    for character_class, caster_type in active_casters.items():
        if caster_type == CasterType.WARLOCK_CASTER:
            warlock_level = level_per_class[character_class]
            pact_magic_slots = by_spell_level(_row(_WARLOCK_SLOTS, warlock_level))

    non_warlock = {
        cls: ct for cls, ct in active_casters.items() if ct != CasterType.WARLOCK_CASTER
    }
    # A lone third-caster doesn't follow the "one third of levels" multiclass rule
    # against the full-caster table (e.g. Monk level 4 gives 2nd-level prepared
    # spells, not the level-1 full-caster slot count) -- it has its own table.
    if len(non_warlock) == 1:
        only_class = list(non_warlock)[0]
        if non_warlock[only_class] == CasterType.THIRD_CASTER:
            third_caster_level = level_per_class[only_class]
            third_caster_slots = _row(_THIRD_CASTER_SLOTS, third_caster_level)
            return SlotTable(by_spell_level(third_caster_slots), pact_magic_slots)

    effective_level = _compute_effective_caster_level(non_warlock, level_per_class)
    full_caster_slots = _row(_FULL_CASTER_SLOTS, effective_level)
    return SlotTable(by_spell_level(full_caster_slots), pact_magic_slots)


class SlotProgression(NamedTuple):
    """When a character gains each of their slots, as character levels."""

    # Spell level -> the character level each slot of that level is gained
    # at, e.g. a full caster's {1: [1, 1, 2, 3], 2: [3, 3, 4], ...}.
    spell_slots: dict[int, list[int]]
    # The character level each Pact Magic slot is gained at, e.g. [1, 2, 11, 17].
    pact_magic_slots: list[int]
    # (character level, slot level) each time the Pact Magic slots' level
    # rises, e.g. [(1, 1), (3, 2), (5, 3), (7, 4), (9, 5)].
    pact_magic_slot_levels: list[tuple[int, int]]


def calculate_slot_progression(
    casters: dict[Definitions.CharacterClass, CasterType],
    class_by_character_level: list[Definitions.CharacterClass],
) -> SlotProgression:
    """How the slots of a character with `casters` build up when they take
    `class_by_character_level[0]` at character level 1, the next entry at
    level 2, and so on."""
    spell_slots: dict[int, list[int]] = {}
    pact_magic_slots: list[int] = []
    pact_magic_slot_levels: list[tuple[int, int]] = []
    level_per_class: dict[Definitions.CharacterClass, int] = {}
    for character_level, character_class in enumerate(class_by_character_level, 1):
        level_per_class[character_class] = level_per_class.get(character_class, 0) + 1
        table = calculate_spell_slots(casters, level_per_class)
        slots, pact_slots = table.spell_slots, table.pact_magic_slots

        for spell_level, count in slots.items():
            gained = spell_slots.setdefault(spell_level, [])
            gained += [character_level] * (count - len(gained))

        pact_count = sum(pact_slots.values())
        pact_magic_slots += [character_level] * (pact_count - len(pact_magic_slots))
        if pact_slots:
            pact_slot_level = max(pact_slots)
            if (
                not pact_magic_slot_levels
                or pact_magic_slot_levels[-1][1] != pact_slot_level
            ):
                pact_magic_slot_levels.append((character_level, pact_slot_level))

    return SlotProgression(
        dict(sorted(spell_slots.items())), pact_magic_slots, pact_magic_slot_levels
    )
