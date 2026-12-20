"""The named spell lists (Notes/spell-identity-plan.md, §3): one per class
that casts spells and one per school, plus ANY. Narrow one by level with
[ ] or up_to(), and join two with |:

    from character_content.spells import lists

    Lists.CLERIC[1]                             # level 1 Cleric spells
    Lists.CLERIC[0]                             # Cleric cantrips
    Lists.CLERIC.up_to(3)                       # Cleric spells of level 1-3
    Lists.CONJURATION[2]                        # level 2 Conjuration spells
    Lists.DIVINATION[1] | Lists.ENCHANTMENT[1]  # Fey Touched's choice
    Lists.ANY[3]                                # every level 3 spell

Each list reads the spells' own rules, so a spell is on a list when its
class says so (rules.classes, rules.level, rules.school), with nothing to
regenerate. They replaced the generated enums of SpellLists.py.
"""

from core.definitions import CharacterClass
from model.content.spell_enums import School
from model.content.spell_list import SpellList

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

# -- The Wizard spells of a school -------------------------------------------
# What a Wizard subclass's Savant feature picks from: "Choose two Wizard
# spells from the Abjuration school ..." (the 2024 school subclasses).


def _wizard(school: School) -> SpellList:
    return SpellList(classes={CharacterClass.WIZARD}, schools={school})


WIZARD_ABJURATION = _wizard(School.ABJURATION)
WIZARD_CONJURATION = _wizard(School.CONJURATION)
WIZARD_DIVINATION = _wizard(School.DIVINATION)
WIZARD_ENCHANTMENT = _wizard(School.ENCHANTMENT)
WIZARD_EVOCATION = _wizard(School.EVOCATION)
WIZARD_ILLUSION = _wizard(School.ILLUSION)
WIZARD_NECROMANCY = _wizard(School.NECROMANCY)
WIZARD_TRANSMUTATION = _wizard(School.TRANSMUTATION)

# -- Every spell -------------------------------------------------------------

ANY = SpellList()
# Spells with the Ritual tag (Ritual Caster's choice is RITUALS[1]).
RITUALS = SpellList(rituals=True)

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
