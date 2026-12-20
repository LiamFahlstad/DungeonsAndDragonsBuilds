"""The modifiers on a combatant: what each comes from, and the questions
every reader of them asks. A combatant is the combat UI's dict. Its
modifiers come from four places:

- its "conditions", names, each a rules condition ("Restrained"), the same
  under a longer custom name ("Restrained by vines"), or a badge, which has no
  rules of its own (model/content/rules_conditions.py); the Invisible
  visibility state is the Invisible condition too;
- its cover (its "visibility_states"), the most protective one;
- its lasting effects (active_effects.py): what a badge it has says it gives
  (Bless's 1d4, Shield of Faith's +2 AC), while it has the badge;
- what it has all the time, its features' and traits' (always_on.py).

What they make of a roll is roll_plans.py's, of a hit hits.py's, of AC
armor_class.py's, of the Hit Point maximum, speeds and size
stats_in_use.py's, and of damage and conditions defenses.py's. Nothing
here imports Qt.
"""

from collections.abc import Callable, Iterable

from attr import evolve

from rules.abilities import Ability
from rules.conditions import Condition
from rules.dice import Dice
from model.content.combat_modifiers import (
    ArmorClass,
    AttackerDistance,
    ConditionImmunity,
    D20Bonus,
    D20Test,
    HitPointMaximum,
    Modifier,
    Speed,
    WhenHit,
    modifier_from_dict,
)
from model.content.rules_conditions import (  # rules_condition: re-exported
    CONDITION_RULES,
    conditions_given_by,
    rules_condition,
)
from model.content.standard_action import StandardAction
from model.creatures.combatants import Visibility

from .active_effects import ActiveEffect, active_effects
from .always_on import always_on_modifiers

# What auras give a creature, on a copy a roll reads (combat/fight/auras.py).
AURAS_KEY = "_auras"


# What a modifier comes from: a rules condition, or the name of a cover or of
# a lasting effect's badge ("Half Cover", "Bless").
Source = Condition | str


# Cover (Rules Glossary): "Half Cover (+2 bonus to AC and Dexterity saving
# throws), Three-Quarters Cover (+5 bonus to AC and Dexterity saving
# throws)". Total Cover can't be targeted, which is the GM's to say.
COVER_RULES: dict[str, tuple[Modifier, ...]] = {
    Visibility.HALF_COVER.value: (
        ArmorClass(2),
        D20Bonus((D20Test.SAVING_THROW,), "2", (Ability.DEXTERITY,)),
    ),
    Visibility.THREE_QUARTERS_COVER.value: (
        ArmorClass(5),
        D20Bonus((D20Test.SAVING_THROW,), "5", (Ability.DEXTERITY,)),
    ),
}


def held_conditions(char: dict) -> list[Condition]:
    """The rules conditions char has, with those they give (Unconscious gives
    Incapacitated and Prone), each once. One that another makes it immune to
    "doesn't affect you in any way" (Petrified's Poisoned), so it's left out.
    The GM's Invisible visibility state is the Invisible condition,
    as the Invisibility spell gives it."""
    held: list[Condition] = []
    names = list(char.get("conditions", []))
    if Visibility.INVISIBLE.value in (char.get("visibility_states") or ()):
        names.append(Condition.INVISIBLE.value)
    for name in names:
        condition = rules_condition(name)
        if condition is not None:
            held += [c for c in conditions_given_by(condition) if c not in held]
    immune = {
        c
        for held_condition in held
        for m in CONDITION_RULES[held_condition]
        if isinstance(m, ConditionImmunity)
        for c in m.conditions
    }
    return [c for c in held if c not in immune]


def has_condition(char: dict, condition: Condition) -> bool:
    """Whether char has `condition`, given by another or under a longer name."""
    return condition in held_conditions(char)


def cover(char: dict) -> str | None:
    """Char's most protective cover ("Half Cover"), if it has any. COVER_RULES
    lists them from the least protective."""
    states = [s for s in char.get("visibility_states", []) if s in COVER_RULES]
    return max(states, key=list(COVER_RULES).index, default=None)


def _badge_modifiers(char: dict) -> list[tuple[ActiveEffect, Modifier]]:
    """Each modifier char's lasting effects give, with the effect, while
    char has its badge."""
    badges = set(char.get("conditions", []))
    return [
        (
            effect,
            modifier_from_dict(data, f"{effect['name']} on {char.get('name')}"),
        )
        for effect in active_effects(char)
        if effect["name"] in badges
        for data in effect["modifiers"]
    ]


def _speed_is_0(char: dict, badges: list[tuple[ActiveEffect, Modifier]]) -> bool:
    """Whether something sets char's Speed to 0: a rules condition
    (Grappled) or a badge (Steady Aim)."""
    setters = [m for c in held_conditions(char) for m in CONDITION_RULES[c]]
    setters += [m for _, m in badges]
    return any(isinstance(m, Speed) and m.set_to == 0 for m in setters)


def _loses_dodge(char: dict, badges: list[tuple[ActiveEffect, Modifier]]) -> bool:
    """loses_dodge, given the modifiers char's badges give."""
    return has_condition(char, Condition.INCAPACITATED) or _speed_is_0(char, badges)


def loses_dodge(char: dict) -> bool:
    """Whether char can't keep the Dodge action's benefits (Rules Glossary,
    Dodge: "You lose these benefits if you have the Incapacitated condition
    or if your Speed is 0")."""
    return _loses_dodge(char, _badge_modifiers(char))


def counted_badge_modifiers(char: dict) -> list[tuple[ActiveEffect, Modifier]]:
    """Each modifier char's lasting effects give, with the effect: an
    effect's count while char has its badge. The Dodge action's count only
    while char can keep them (loses_dodge)."""
    pairs = _badge_modifiers(char)
    if not any(effect["name"] == StandardAction.DODGE for effect, _ in pairs):
        return pairs
    if _loses_dodge(char, pairs):
        return [
            (effect, m) for effect, m in pairs if effect["name"] != StandardAction.DODGE
        ]
    return pairs


def effect_modifiers(char: dict) -> list[tuple[str, Modifier]]:
    """Each modifier char's lasting effects give, with the effect's name: an
    effect's count while char has its badge."""
    return [(effect["name"], m) for effect, m in counted_badge_modifiers(char)]


def modifiers_on(char: dict) -> list[tuple[Source, Modifier]]:
    """Each modifier on char, with what it comes from: its rules conditions'
    (the Condition), its cover's, its lasting effects' and its always-on
    features' and traits' (their names)."""
    held = held_conditions(char)
    pairs: list[tuple[Source, Modifier]] = [
        (condition, modifier)
        for condition in held
        for modifier in CONDITION_RULES[condition]
    ]
    where = cover(char)
    if where is not None:
        pairs += [(where, modifier) for modifier in COVER_RULES[where]]
    pairs += effect_modifiers(char) + always_on_modifiers(char, held)
    return pairs + list(char.get(AURAS_KEY) or ())


def counted_once(char: dict) -> list[tuple[str, Modifier]]:
    """Each modifier on char (modifiers_on) by what gives it, each once: two
    of the same effect don't add up (Rules Glossary, Combining Game
    Effects). A reader keeps the kinds it counts: `[(label, m) for label, m
    in counted_once(char) if isinstance(m, Speed)]`."""
    seen: list[tuple[str, Modifier]] = []
    for source, modifier in modifiers_on(char):
        pair = (source_label(source), modifier)
        if pair not in seen:
            seen.append(pair)
    return seen


def source_label(source: Source) -> str:
    return source.value if isinstance(source, Condition) else source


def asks_distance(modifier: AttackerDistance) -> bool:
    """Whether a modifier counts only for an attacker at some distance from
    the creature it's on (`within_ft`, `farther_than_ft`: Prone's,
    Paralyzed's and Unconscious's 5 feet)."""
    return modifier.within_ft is not None or modifier.farther_than_ft is not None


def settled_by_distance(modifier: AttackerDistance, feet: int | None) -> bool | None:
    """Whether a modifier's attacker distance (`within_ft`,
    `farther_than_ft`) holds for an attacker `feet` feet from the
    creature the modifier is on. None for one that asks no distance, or with
    no distance (either creature off the map, or no attacker known): the
    GM's to judge."""
    within, farther = modifier.within_ft, modifier.farther_than_ft
    if feet is None or (within is None and farther is None):
        return None
    if within is not None:
        return feet <= within
    return farther is not None and feet > farther


def at_distance_label(label: str, distance_ft: int | None) -> str:
    """A label with the distance that settled its `when`: "Tiger is Prone,
    attacker 5 ft. away"."""
    return f"{label}, attacker {distance_ft} ft. away"


def whose_label(char: dict | None, source: Source) -> str:
    """What a modifier comes from, in a note about an attack, which has two
    sides: "Tiger is Restrained", "Pirate's Exhaustion", "Pirate's Bless"."""
    name = char["name"] if char is not None else "The attacker"
    if isinstance(source, Condition) and source != Condition.EXHAUSTION:
        return f"{name} is {source.value}"
    return f"{name}'s {source_label(source)}"


def rolled_modifiers(
    modifiers: Iterable[Modifier],
    levels_up: int,
    roll: Callable[[Dice], int] = Dice.roll,
) -> tuple[Modifier, ...]:
    """`modifiers` as a badge keeps them once given: a HitPointMaximum's
    dice rolled with `roll` and its upcast added for each of `levels_up`
    slot levels above the spell's (Aid at level 3: 5 + 5), and a WhenHit
    keeps `levels_up` for the effect it uses (Armor of Agathys' Cold damage).
    The rest as they are."""
    kept: list[Modifier] = []
    for modifier in modifiers:
        if isinstance(modifier, WhenHit):
            kept.append(evolve(modifier, levels_up=levels_up))
            continue
        if not isinstance(modifier, HitPointMaximum) or modifier.rolled:
            kept.append(modifier)
            continue
        # An upcast goes the way the amount does (all up or all down).
        upcast = modifier.upcast
        if upcast is not None and modifier.amount.maximum < 0:
            upcast = -upcast
        total = roll(modifier.amount)
        if upcast is not None:
            total += sum(roll(upcast) for _ in range(levels_up))
        if total:
            kept.append(HitPointMaximum(Dice(bonus=total)))
    return tuple(kept)
