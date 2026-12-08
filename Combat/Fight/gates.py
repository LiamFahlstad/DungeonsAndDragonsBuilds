"""Who an effect works on, and what its save gates do to one target's save
(Model/Content/CombatGates.py; Notes/combat-effects-plan/, step 9.10).
Qt-free.

A creature's type is its stat block's; a player's is Humanoid (every 2024
species is), unless one of their features says otherwise in a
`creature_type` attribute (Ebon Blade's Death Coil: "Your creature type
becomes Undead"). Each test of a SaveGate is settled from the target, as a
distance settles Prone's: it holds, it doesn't (the gate is left out), or it
can't be told and is said to the GM with the gate's `when` (plan principle
8).
"""

from dataclasses import dataclass

from Combat.Effects.always_on import SaveAgainst, features_of
from Combat.Effects.modifiers import has_condition
from Combat.Effects.sides import on_party_side
from Combat.Effects.stats_in_use import size_in_use
from Model.Content.CombatGates import (
    CombatGates,
    CreatureType,
    GateSide,
    SaveGate,
    SaveGateResult,
)
from Model.Content.CombatModifiers import (
    AutoFail,
    D20Mode,
    D20Test,
    Modifier,
    RollMode,
)
from Model.Content.CombatTriggers import SIZES


def creature_type_of(char: dict) -> CreatureType | None:
    """Char's creature type: a feature's `creature_type`, a player's
    Humanoid, a stat block's; None when it isn't one type (a summon's "your
    choice") or isn't known."""
    for feature in features_of(char):
        if feature.creature_type is not None:
            return feature.creature_type
    if char.get("_is_player"):
        return CreatureType.HUMANOID
    stated = char.get("monster_type")
    try:
        # A MonsterType (or its text, from a log) has CreatureType's values.
        return CreatureType(stated)
    except ValueError:
        return None


def _a(kind: CreatureType) -> str:
    return f"{'an' if kind.value[0] in 'AEIOU' else 'a'} {kind.value}"


def unaffected_text(char: dict, gates: CombatGates | None, label: str) -> str:
    """Why `label`'s effect passes char over, for the log ("Ogre is a
    Giant: Hold Person affects only a Humanoid"), or "" when it affects
    char, or char's type isn't known."""
    if gates is None or not gates.creature_types:
        return ""
    kind = creature_type_of(char)
    if kind is None or kind in gates.creature_types:
        return ""
    only = " or ".join(_a(t) for t in gates.creature_types)
    return f"{char['name']} is {_a(kind)}: {label} affects only {only}"


def _settle(gate: SaveGate, char: dict, user_side: bool | None) -> list[str] | None:
    """Whether each of gate's tests holds for char: None when one doesn't,
    else the tests that can't be told, as text for the GM ([]: all hold)."""
    unknown: list[str] = []
    if gate.creature_types:
        kind = creature_type_of(char)
        if kind is None:
            unknown.append(f"it's {' or '.join(_a(t) for t in gate.creature_types)}")
        elif kind not in gate.creature_types:
            return None
    if gate.size_at_least is not None:
        size = size_in_use(char)
        if size is None:
            unknown.append(f"it's {gate.size_at_least.value} or larger")
        elif SIZES.index(size) < SIZES.index(gate.size_at_least):
            return None
    if gate.immune_to and not any(_immune(char, c.value) for c in gate.immune_to):
        return None
    if gate.conditions and not any(has_condition(char, c) for c in gate.conditions):
        return None
    if gate.side is not None:
        wanted = gate.side is GateSide.USERS
        if user_side is None:
            unknown.append(
                "it's on its user's side (willing)"
                if wanted
                else "it's fighting its user"
            )
        elif on_party_side(char) is not (user_side if wanted else not user_side):
            return None
    if gate.when:
        unknown.append(gate.when)
    return unknown


def _immune(char: dict, condition: str) -> bool:
    from .saves import is_immune_to  # saves.py imports this module

    return is_immune_to(char, condition)


@dataclass(frozen=True)
class GatedSave:
    """What an effect's save gates do to one target's save: `succeeds`, why
    it succeeds without a roll ("" if it doesn't); `no_save`, why it makes
    none and takes the effect (SaveGateResult.NO_SAVE); `sources`, the modes
    and failures that count, as (label, modifier), a `when` on those the GM
    judges; `notes`, automatic successes and saves not made that the GM
    judges."""

    succeeds: str = ""
    no_save: str = ""
    sources: tuple[tuple[str, Modifier], ...] = ()
    notes: tuple[str, ...] = ()


def gated_save(char: dict, against: SaveAgainst | None, label: str) -> GatedSave:
    """What `against`'s gates (SaveAgainst.gates, from the effect's row) do
    to char's save, `label` naming them in the log ("Shatter")."""
    gates = against.gates if against is not None else None
    if gates is None or not gates.saves:
        return GatedSave()
    user_side = against.user_on_party_side if against is not None else None
    sources: list[tuple[str, Modifier]] = []
    notes: list[str] = []
    for gate in gates.saves:
        settled = _settle(gate, char, user_side)
        if settled is None:
            continue
        when = " and ".join(settled)
        if gate.gives in (SaveGateResult.SUCCEEDS, SaveGateResult.NO_SAVE):
            succeeds = gate.gives is SaveGateResult.SUCCEEDS
            if not when:
                said = f"{label}: {gate.text[0].lower()}{gate.text[1:]}"
                return GatedSave(succeeds=said) if succeeds else GatedSave(no_save=said)
            what = "succeeds automatically" if succeeds else "makes no save"
            notes.append(f"{label}: {what} if {when}")
            continue
        if gate.gives is SaveGateResult.FAILS:
            sources.append((label, AutoFail((D20Test.SAVING_THROW,), when=when)))
            continue
        mode = (
            RollMode.ADVANTAGE
            if gate.gives is SaveGateResult.ADVANTAGE
            else RollMode.DISADVANTAGE
        )
        sources.append((label, D20Mode((D20Test.SAVING_THROW,), mode, when=when)))
    return GatedSave(sources=tuple(sources), notes=tuple(notes))
