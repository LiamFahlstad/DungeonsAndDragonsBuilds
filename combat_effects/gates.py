"""Who an effect works on, and how a target's saving throw against it goes,
by what the target is (Notes/active/combat-effects-plan/, step 9.10): fields
instead of "Humanoids only" or "a Construct has Disadvantage" in a note.

    CombatGates(creature_types=(CreatureType.HUMANOID,))          # Hold Person
    CombatGates(saves=(
        SaveGate(SaveGateResult.DISADVANTAGE,
                 creature_types=(CreatureType.CONSTRUCT,)),
    ))                                                            # Shatter
    SaveGate(SaveGateResult.ADVANTAGE, size_at_least=CreatureSize.LARGE)
                                                                  # Ensnaring Strike
    SaveGate(SaveGateResult.NO_SAVE, side=GateSide.USERS)         # Enlarge/Reduce:
                                                                  # a willing target
    SaveGate(SaveGateResult.SUCCEEDS, immune_to=(Condition.EXHAUSTION,))   # Sleep

`creature_types`: a creature of another type isn't affected at all; the
dialog passes over it and logs why. A SaveGate gives a target's save
Advantage, Disadvantage, a success or a failure when each of its tests
holds for that target; several tests in one gate must all hold, and two
gates are two ways ("creatures that don't sleep, or are immune to
Exhaustion" is two). The fight settles each test where it rolls the save
(combat/lasting_effects/gates.py); one it can't tell, and a `when`, are said to the
GM instead (plan principle 8).
"""

from enum import Enum, StrEnum
from typing import Any

import attr

from rules.conditions import Condition
from rules.creatures import CreatureSize


class CreatureType(StrEnum):
    """The Monster Manual's creature types, as a stat block names them (the
    same values as engine/creatures/combatants.py's MonsterType, which this
    module can't import)."""

    ABERRATION = "Aberration"
    BEAST = "Beast"
    CELESTIAL = "Celestial"
    CONSTRUCT = "Construct"
    DRAGON = "Dragon"
    ELEMENTAL = "Elemental"
    FEY = "Fey"
    FIEND = "Fiend"
    GIANT = "Giant"
    HUMANOID = "Humanoid"
    MONSTROSITY = "Monstrosity"
    OOZE = "Ooze"
    PLANT = "Plant"
    UNDEAD = "Undead"


class SaveGateResult(StrEnum):
    """What a SaveGate that holds does to the target's save. SUCCEEDS: it
    succeeds without a roll, so the effect does what a success does;
    NO_SAVE: it makes none and takes the effect as on a failure, though it
    didn't fail one (Enlarge/Reduce's willing target, whom only "an
    unwilling creature" saves against)."""

    ADVANTAGE = "Advantage"
    DISADVANTAGE = "Disadvantage"
    SUCCEEDS = "succeeds"
    FAILS = "fails"
    NO_SAVE = "no save"


class GateSide(StrEnum):
    """Which side of the fight the target is on, from the effect's user:
    its own (an ally, so willing: Enlarge/Reduce's "an unwilling creature"
    saves), or the other (one it's fighting: Charm Person's "if you or your
    allies are fighting it")."""

    USERS = "user's side"
    OTHER = "other side"


@attr.frozen
class SaveGate:
    """The target's save against the effect `gives` this when every test
    set holds: it's one of `creature_types`, at least `size_at_least`, has
    Immunity to one of `immune_to`, has one of `conditions`, is on `side`;
    and `when`, which the GM judges ("it doesn't sleep")."""

    gives: SaveGateResult
    creature_types: tuple[CreatureType, ...] = ()
    size_at_least: CreatureSize | None = None
    immune_to: tuple[Condition, ...] = ()
    conditions: tuple[Condition, ...] = ()
    side: GateSide | None = None
    when: str = ""

    def __attrs_post_init__(self):
        object.__setattr__(self, "gives", SaveGateResult(self.gives))
        for name, kind in (
            ("creature_types", CreatureType),
            ("immune_to", Condition),
            ("conditions", Condition),
        ):
            values = getattr(self, name)
            if not isinstance(values, (tuple, list)):
                raise ValueError(f"{name} is a tuple, not {values!r}")
            object.__setattr__(self, name, tuple(kind(v) for v in values))
        if self.size_at_least is not None:
            object.__setattr__(self, "size_at_least", CreatureSize(self.size_at_least))
        if self.side is not None:
            object.__setattr__(self, "side", GateSide(self.side))
        if not isinstance(self.when, str):
            raise ValueError(f"when is text, not {self.when!r}")
        if not self.tests and not self.when.strip():
            raise ValueError(
                "A SaveGate says when it holds: creature_types, size_at_least,"
                " immune_to, conditions, side or when"
            )

    @property
    def tests(self) -> bool:
        """Whether it has a test the fight can settle (anything but `when`)."""
        return bool(
            self.creature_types
            or self.size_at_least is not None
            or self.immune_to
            or self.conditions
            or self.side is not None
        )

    @property
    def text(self) -> str:
        """What it says, for the picker row's note: "A Construct has
        Disadvantage on the save", "A creature that is Large or larger has
        Advantage on the save"."""
        if self.creature_types:
            who = _types_text(self.creature_types)
            who = who[0].upper() + who[1:]
        else:
            who = "A creature"
        quals = []
        if self.size_at_least is not None:
            quals.append(f"that is {self.size_at_least.value} or larger")
        if self.immune_to:
            names = " or ".join(c.value for c in self.immune_to)
            quals.append(f"with Immunity to {names}")
        if self.conditions:
            names = " or ".join(c.value for c in self.conditions)
            quals.append(f"with the {names} condition")
        if self.side is GateSide.USERS:
            quals.append("on its user's side (willing)")
        elif self.side is GateSide.OTHER:
            quals.append("fighting its user")
        what = {
            SaveGateResult.ADVANTAGE: "has Advantage on the save",
            SaveGateResult.DISADVANTAGE: "has Disadvantage on the save",
            SaveGateResult.SUCCEEDS: "succeeds on the save automatically",
            SaveGateResult.FAILS: "fails the save automatically",
            SaveGateResult.NO_SAVE: "makes no save and takes the effect",
        }[self.gives]
        text = " ".join([who, *quals, what])
        return f"{text} if {self.when}" if self.when else text


def _types_text(types: tuple[CreatureType, ...]) -> str:
    """ "a Construct", "a Fiend or an Undead"."""
    return " or ".join(
        f"{'an' if t.value[0] in 'AEIOU' else 'a'} {t.value}" for t in types
    )


@attr.frozen
class CombatGates:
    """Who the effect works on (`creature_types`: only these; empty, any),
    and its SaveGates."""

    creature_types: tuple[CreatureType, ...] = ()
    saves: tuple[SaveGate, ...] = ()

    def __attrs_post_init__(self):
        if not isinstance(self.creature_types, (tuple, list)):
            raise ValueError(f"creature_types is a tuple, not {self.creature_types!r}")
        object.__setattr__(
            self, "creature_types", tuple(CreatureType(t) for t in self.creature_types)
        )
        if not isinstance(self.saves, (tuple, list)) or not all(
            isinstance(gate, SaveGate) for gate in self.saves
        ):
            raise ValueError(
                "saves are SaveGate, like SaveGate(SaveGateResult.ADVANTAGE,"
                f" size_at_least=CreatureSize.LARGE), not {self.saves!r}"
            )
        object.__setattr__(self, "saves", tuple(self.saves))
        if not self.creature_types and not self.saves:
            raise ValueError("CombatGates needs creature_types or saves")

    @property
    def notes(self) -> tuple[str, ...]:
        """What it says, for the picker row: "It affects only a Humanoid.",
        then each gate's text."""
        lead = (
            (f"It affects only {_types_text(self.creature_types)}.",)
            if self.creature_types
            else ()
        )
        return (*lead, *(f"{gate.text}." for gate in self.saves))

    def to_dict(self) -> dict:
        """The gates as plain data, leaving out what's at its default."""
        data: dict = {}
        if self.creature_types:
            data["creature_types"] = [t.value for t in self.creature_types]
        if self.saves:
            data["saves"] = [_gate_to_dict(gate) for gate in self.saves]
        return data

    @classmethod
    def from_dict(cls, data: Any, where: str = "an effect") -> "CombatGates":
        """The gates `data` describes (what to_dict writes). ValueError naming
        `where` when a key is unknown or a value is wrong."""
        try:
            values = _mapping(data, ("creature_types", "saves"))
            saves = values.get("saves", ())
            if not isinstance(saves, (list, tuple)):
                raise ValueError(f"saves: expected a list, got {saves!r}")
            return cls(
                creature_types=tuple(values.get("creature_types", ())),
                saves=tuple(_gate_from_dict(item) for item in saves),
            )
        except (TypeError, ValueError) as error:
            raise ValueError(f"Invalid gates of {where}: {error}") from error


_GATE_KEYS = tuple(f.name for f in attr.fields(SaveGate))


def _gate_to_dict(gate: SaveGate) -> dict:
    data: dict = {}
    for field in attr.fields(type(gate)):
        value = getattr(gate, field.name)
        if value == field.default and field.name != "gives":
            continue
        if isinstance(value, tuple):
            data[field.name] = [item.value for item in value]
        else:
            data[field.name] = value.value if isinstance(value, Enum) else value
    return data


def _gate_from_dict(data: Any) -> SaveGate:
    values = _mapping(data, _GATE_KEYS)
    if "gives" not in values:
        raise ValueError(f"a save gate needs 'gives', got {data!r}")
    for name in ("creature_types", "immune_to", "conditions"):
        if name in values:
            if not isinstance(values[name], (list, tuple)):
                raise ValueError(f"{name}: expected a list, got {values[name]!r}")
            values[name] = tuple(values[name])
    return SaveGate(**values)


def _mapping(data: Any, known: tuple[str, ...]) -> dict:
    if not isinstance(data, dict):
        raise ValueError(f"expected an object, got {data!r}")
    unknown = sorted(set(data) - set(known))
    if unknown:
        raise ValueError(f"unknown key(s) {unknown}, known: {list(known)}")
    return dict(data)
