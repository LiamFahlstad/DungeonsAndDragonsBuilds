"""The named spell lists (Notes/spell-identity-plan.md, §3): one per class
that casts spells and one per school, plus ANY. Narrow one by level with
[ ] or up_to(), and join two with |:

    from CharacterContent.Spells import Lists

    Lists.CLERIC[1]                             # ClericLevel1Spells
    Lists.CLERIC[0]                             # ClericLevel0Spells (cantrips)
    Lists.CLERIC.up_to(3)                       # ClericSpellsUpTo3
    Lists.CONJURATION[2]                        # ConjurationLevel2Spells
    Lists.DIVINATION[1] | Lists.ENCHANTMENT[1]  # Fey Touched's choice
    Lists.ANY[3]                                # Level3Spells

Each list reads the spells' own rules, so a spell is on a list when its
class says so (rules.classes, rules.level, rules.school), with nothing to
regenerate. These replace the generated enums of SpellLists.py once the
migration in the plan has moved every caller over.
"""

from Core.Definitions import CharacterClass
from Model.Content.SpellEnums import School
from Model.Content.SpellList import SpellList

# -- By class ----------------------------------------------------------------

ARTIFICER = SpellList.of_class(CharacterClass.ARTIFICER)
BARD = SpellList.of_class(CharacterClass.BARD)
CLERIC = SpellList.of_class(CharacterClass.CLERIC)
DRUID = SpellList.of_class(CharacterClass.DRUID)
PALADIN = SpellList.of_class(CharacterClass.PALADIN)
RANGER = SpellList.of_class(CharacterClass.RANGER)
SORCERER = SpellList.of_class(CharacterClass.SORCERER)
WARLOCK = SpellList.of_class(CharacterClass.WARLOCK)
WIZARD = SpellList.of_class(CharacterClass.WIZARD)

# -- By school ---------------------------------------------------------------

ABJURATION = SpellList.of_school(School.ABJURATION)
CONJURATION = SpellList.of_school(School.CONJURATION)
DIVINATION = SpellList.of_school(School.DIVINATION)
ENCHANTMENT = SpellList.of_school(School.ENCHANTMENT)
EVOCATION = SpellList.of_school(School.EVOCATION)
ILLUSION = SpellList.of_school(School.ILLUSION)
NECROMANCY = SpellList.of_school(School.NECROMANCY)
TRANSMUTATION = SpellList.of_school(School.TRANSMUTATION)

# -- Every spell -------------------------------------------------------------

ANY = SpellList()

BY_CLASS: dict[CharacterClass, SpellList] = {
    CharacterClass.ARTIFICER: ARTIFICER,
    CharacterClass.BARD: BARD,
    CharacterClass.CLERIC: CLERIC,
    CharacterClass.DRUID: DRUID,
    CharacterClass.PALADIN: PALADIN,
    CharacterClass.RANGER: RANGER,
    CharacterClass.SORCERER: SORCERER,
    CharacterClass.WARLOCK: WARLOCK,
    CharacterClass.WIZARD: WIZARD,
}

BY_SCHOOL: dict[School, SpellList] = {
    School.ABJURATION: ABJURATION,
    School.CONJURATION: CONJURATION,
    School.DIVINATION: DIVINATION,
    School.ENCHANTMENT: ENCHANTMENT,
    School.EVOCATION: EVOCATION,
    School.ILLUSION: ILLUSION,
    School.NECROMANCY: NECROMANCY,
    School.TRANSMUTATION: TRANSMUTATION,
}
