"""Small functions that write plain English from values: an article, a list,
a condition, parts that may be empty. They know nothing of the rules, so
any package can use them (the combat simulator's notes and questions, the
stat blocks' text)."""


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


def joined(*parts: str) -> str:
    """The parts that aren't empty, joined with spaces:
    joined("The ogre makes two attacks.", "", "It can replace one.") is
    "The ogre makes two attacks. It can replace one."."""
    return " ".join(part for part in parts if part)
