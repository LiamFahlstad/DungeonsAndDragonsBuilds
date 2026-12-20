"""A combatant's ability modifiers, from the scores its dict keeps. Qt-free,
below armor_class.py and combat/fight/saves.py, which both read them."""

from rules.numbers import ability_modifier


def ability_modifier_of(char: dict, ability: str) -> int:
    """Char's ability modifier for `ability` ("DEX", ...: the short names its
    "Ability Scores" are kept under), from its score; 0 without one."""
    scores = char.get("Ability Scores") or {}
    return ability_modifier(scores[ability]) if ability in scores else 0
