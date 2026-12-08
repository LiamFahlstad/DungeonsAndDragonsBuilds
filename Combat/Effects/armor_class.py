"""A combatant's AC with its modifiers in it (a base, bonuses, a floor, its
cover), and what changed it, for its card. Qt-free.
"""

from Core.Definitions import Ability
from Core.Rules import ability_modifier
from Model.Content.CombatModifiers import (
    ArmorClass,
    ArmorClassBase,
    ArmorClassMinimum,
    Modifier,
)

from .modifiers import COVER_RULES, cover, modifiers_on, source_label


def _ability_bonus(char: dict, ability: Ability) -> int:
    scores = char.get("Ability Scores") or {}
    score = scores.get(ability.short_name)
    return ability_modifier(score) if isinstance(score, int) else 0


def _own_armor_modifiers(char: dict) -> list[tuple[str, Modifier]]:
    """The AC modifiers on char but its cover's, each once: two of the same
    effect don't add up (Rules Glossary, Combining Game Effects)."""
    where = cover(char)
    seen: list[tuple[str, Modifier]] = []
    for source, modifier in modifiers_on(char):
        pair = (source_label(source), modifier)
        if (
            source != where
            and pair not in seen
            and isinstance(modifier, (ArmorClass, ArmorClassBase, ArmorClassMinimum))
        ):
            seen.append(pair)
    return seen


def _armor_class_steps(char: dict, stored: int) -> tuple[int, list[str]]:
    """Char's AC from `stored` (armor_class), and what made it that, in the
    order it counts: a base only when it beats `stored`, a floor only when
    it lifts the AC, every bonus and the cover ("Mage Armor 13 + DEX",
    "Shield of Faith +2", "Barkskin at least 17", "Half Cover +2")."""
    pairs = _own_armor_modifiers(char)
    armor, changes = stored, []
    best = None
    for label, m in pairs:
        if isinstance(m, ArmorClassBase):
            value = m.base + sum(_ability_bonus(char, a) for a in m.abilities)
            if value > armor:
                armor = value
                added = "".join(f" + {a.short_name}" for a in m.abilities)
                best = f"{label} {m.base}{added}"
    changes += [best] if best else []
    for label, m in pairs:
        if isinstance(m, ArmorClass):
            armor += m.bonus
            changes.append(f"{label} {m.bonus:+d}")
    floors = [
        (m.value, label) for label, m in pairs if isinstance(m, ArmorClassMinimum)
    ]
    if floors and max(floors)[0] > armor:
        armor, label = max(floors)
        changes.append(f"{label} at least {armor}")
    where = cover(char)
    if where is not None and cover_armor_bonus(char):
        armor += cover_armor_bonus(char)
        changes.append(f"{where} +{cover_armor_bonus(char)}")
    return armor, changes


def armor_class(char: dict, stored: int) -> int:
    """Char's AC with its modifiers in it, from the AC it has (`stored`: its
    stat block's or sheet's). The best of that and each ArmorClassBase, then
    what adds to it (ArmorClass), then at least each ArmorClassMinimum, and
    then its cover, which adds to whatever its AC is."""
    return _armor_class_steps(char, stored)[0]


def armor_class_text(char: dict, stored: int) -> str:
    """Char's AC as a card shows it: "15", or with what changes it, "17 (15;
    Shield of Faith +2)", "19 (13; Barkskin at least 17, Half Cover +2)"."""
    armor, changes = _armor_class_steps(char, stored)
    return f"{armor} ({stored}; {', '.join(changes)})" if changes else str(stored)


def armor_class_bonus(char: dict, stored: int | None = None) -> int:
    """What char's modifiers do to its AC, as a number added to `stored`
    (the AC it has; armor_class). With no AC to start from, only what adds
    to one counts: its cover's and its effects' ArmorClass."""
    if stored is None:
        return cover_armor_bonus(char) + sum(
            m.bonus for _, m in _own_armor_modifiers(char) if isinstance(m, ArmorClass)
        )
    return armor_class(char, stored) - stored


def cover_armor_bonus(char: dict) -> int:
    """What char's cover alone adds to its AC."""
    where = cover(char)
    if where is None:
        return 0
    return sum(m.bonus for m in COVER_RULES[where] if isinstance(m, ArmorClass))


def armor_class_notes(char: dict) -> list[str]:
    """What changes char's AC, but cover: "Shield of Faith: +2 AC", "Mage
    Armor: base AC 13 + DEX", "Barkskin: AC at least 17"."""
    notes = []
    for label, m in _own_armor_modifiers(char):
        if isinstance(m, ArmorClass):
            notes.append(f"{label}: {m.bonus:+d} AC")
        elif isinstance(m, ArmorClassBase):
            added = "".join(f" + {a.short_name}" for a in m.abilities)
            notes.append(f"{label}: base AC {m.base}{added}")
        elif isinstance(m, ArmorClassMinimum):
            notes.append(f"{label}: AC at least {m.value}")
    return notes
