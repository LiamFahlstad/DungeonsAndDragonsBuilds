"""Small functions that write plain English from values: an article, a list,
a condition, parts that may be empty. They know nothing of the rules, so
any package can use them (the combat simulator's notes and questions, the
stat blocks' text)."""

from enum import Enum


def a_or_an(word: str) -> str:
    """The word with its indefinite article: a_or_an("melee attack") is "a
    melee attack", a_or_an("Undead") "an Undead"."""
    return f"an {word}" if word[:1].lower() in "aeiou" else f"a {word}"


def and_list(items: list[str]) -> str:
    """The items as a list in a sentence: "A", "A and B", "A, B and C"."""
    if len(items) == 1:
        return items[0]
    return f"{', '.join(items[:-1])} and {items[-1]}"


def if_clause(condition: str) -> str:
    """What follows a phrase that holds only if `condition` does: if_clause(
    "it's Bloodied") is " if it's Bloodied", and if_clause("") is ""."""
    return f" if {condition}" if condition else ""


def plural(count: int, word: str) -> str:
    """The count with its word, plural unless the count is one: plural(1,
    "round") is "1 round", plural(8, "round") "8 rounds"."""
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def name_with_note(name: str, note: str) -> str:
    """A name with its note in parentheses, when it has one:
    "Regeneration (Slaad Only)" or "Regeneration"."""
    return f"{name} ({note})" if note else name


# Words a title keeps in lower case unless they come first.
_SMALL_TITLE_WORDS = {"a", "an", "and", "at", "in", "of", "on", "the", "to"}


def title_from_id(name: str) -> str:
    """A snake_case id as a title: title_from_id("wrath_of_durmor") is
    "Wrath of Durmor"."""
    words = name.split("_")
    return " ".join(
        word if i and word in _SMALL_TITLE_WORDS else word.capitalize()
        for i, word in enumerate(words)
    )


def joined(*parts: str) -> str:
    """The parts that aren't empty, joined with spaces:
    joined("The ogre makes two attacks.", "", "It can replace one.") is
    "The ogre makes two attacks. It can replace one."."""
    return " ".join(part for part in parts if part)


def enum_text(value: object) -> str:
    """The text of a value that's an enum member where it's built and its
    plain string once a saved log gives it back (DamageType.FIRE or "Fire":
    "Fire"). Most of these enums are `(str, Enum)`, whose str() is
    "DamageType.FIRE", so they can't simply be formatted. Comparing needs
    no helper: a str enum already equals its text."""
    return value.value if isinstance(value, Enum) else str(value)
