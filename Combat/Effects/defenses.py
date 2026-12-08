"""The damage defenses (Resistance, Immunity, Vulnerability) and condition
immunities a combatant's modifiers give it. Qt-free.
"""

from Model.Content.CombatModifiers import (
    ConditionImmunity,
    DamageImmunity,
    Resistance,
    Vulnerability,
)

from .modifiers import modifiers_on, source_label


def _damage_modifier(char: dict, kind: type, damage_type: str) -> bool:
    """Whether a modifier of `kind` (Resistance, DamageImmunity,
    Vulnerability) on char covers `damage_type`: none listed means all."""
    return any(
        isinstance(m, (Resistance, DamageImmunity, Vulnerability))
        and type(m) is kind
        and (not m.damage_types or any(t.value == damage_type for t in m.damage_types))
        for _, m in modifiers_on(char)
    )


def resists(char: dict, damage_type: str) -> bool:
    """Whether char's modifiers give it Resistance to `damage_type`."""
    return _damage_modifier(char, Resistance, damage_type)


def immune_to_damage(char: dict, damage_type: str) -> bool:
    """Whether char's modifiers give it Immunity to `damage_type`."""
    return _damage_modifier(char, DamageImmunity, damage_type)


def vulnerable_to(char: dict, damage_type: str) -> bool:
    """Whether char's modifiers give it Vulnerability to `damage_type`."""
    return _damage_modifier(char, Vulnerability, damage_type)


# The card's words for each kind of damage defense, the order it lists them.
DEFENSE_WORDS: tuple[tuple[type, str], ...] = (
    (Vulnerability, "Vulnerable"),
    (Resistance, "Resist"),
    (DamageImmunity, "Immune"),
)


def defenses_from_modifiers(char: dict) -> dict[str, list[str]]:
    """The damage defenses and condition immunities char's modifiers give,
    by the card's word for them, each with where it comes from, once:
    {"Resist": ["Bludgeoning, Piercing, Slashing (Rage)"], "Cond. Immune":
    ["Frightened (Heroism)"]}. None listed is all damage (Petrified)."""
    found: dict[str, list[str]] = {}
    for source, m in modifiers_on(char):
        if isinstance(m, ConditionImmunity):
            word, names = "Cond. Immune", [c.value for c in m.conditions]
        elif isinstance(m, (Resistance, DamageImmunity, Vulnerability)):
            word = next(w for kind, w in DEFENSE_WORDS if type(m) is kind)
            names = [t.value for t in m.damage_types] or ["all damage"]
        else:
            continue
        text = f"{', '.join(names)} ({source_label(source)})"
        if text not in found.setdefault(word, []):
            found[word].append(text)
    return found


def immune_to_condition(char: dict, condition: str) -> bool:
    """Whether char's modifiers make it immune to `condition` (Petrified's
    Poisoned): then that says nothing about its own immunities."""
    return any(
        isinstance(m, ConditionImmunity)
        and any(c.value == condition for c in m.conditions)
        for _, m in modifiers_on(char)
    )
