"""Print the structured MonsterAbility subclasses, read live from the model/creatures/monster_abilities package.

Usage (from the repo root):
    python .claude/skills/monster-stat-blocks/abilities.py                # every subclass
    python .claude/skills/monster-stat-blocks/abilities.py MeleeAttack    # just these

For each subclass (a dataclass): its own fields, the arguments it is made with (keyword-only), with
defaults; the options every ability takes as well; whether `name` is written by the class (then you
must not pass `name=`), its docstring, and the text it generates. In the generated text, string
fields show as <field> so you can see where each one lands. Numbers and enums use their defaults;
a required field that isn't a string (an attack's `damage`) uses the sample in SAMPLES.
Because this reads the code itself, it is always current - prefer it over any copied reference.
"""

import argparse
import dataclasses
import inspect
import sys
from enum import Enum
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from rules.damage import DamageType  # noqa: E402
from combat_effects.combat_effect import CombatDamage  # noqa: E402
from model.creatures import monster_abilities  # noqa: E402
from model.creatures.monster_abilities import (  # noqa: E402
    actions,
    attacks,
    base,
    saving_throws,
    species_traits,
    traits,
)

Base = monster_abilities.MonsterAbility

# A value for each required field that isn't a string, to build the example.
SAMPLES = {"damage": (CombatDamage("1d8 + 3", DamageType.SLASHING),)}


# The package's modules in reading order: the classes are listed module by module.
MODULE_ORDER = [
    m.__name__ for m in (base, attacks, saving_throws, traits, actions, species_traits)
]


def subclasses() -> list[type]:
    found = [
        obj
        for _, obj in inspect.getmembers(monster_abilities, inspect.isclass)
        if issubclass(obj, Base)
        and obj is not Base
        and obj.__module__.startswith(monster_abilities.__name__ + ".")
    ]
    return sorted(
        found,
        key=lambda cls: (
            MODULE_ORDER.index(cls.__module__),
            inspect.getsourcelines(cls)[1],
        ),
    )


# The options every ability takes (recharge, per_day, ...): MonsterAbility's keyword-only fields.
OPTIONS = {f.name for f in dataclasses.fields(Base) if f.kw_only}


def own_fields(cls: type) -> list[dataclasses.Field]:
    """The fields it is made with that are its own: not the options every ability takes."""
    return [f for f in dataclasses.fields(cls) if f.init and f.name not in OPTIONS]


def field_text(field: dataclasses.Field) -> str:
    if field.default is not dataclasses.MISSING:
        default = field.default
        shown = (
            f"{type(default).__name__}.{default.name}"
            if isinstance(default, Enum)
            else repr(default)
        )
        return f"{field.name}={shown}"
    return field.name


def example(cls: type) -> str:
    if cls.__subclasses__():
        names = ", ".join(sub.__name__ for sub in cls.__subclasses__())
        return f"(a base class: write one of {names})"
    kwargs = {}
    for field in own_fields(cls):
        required = field.default is dataclasses.MISSING
        if field.type is str:
            kwargs[field.name] = f"<{field.name}>"
        elif field.name in SAMPLES and required:
            kwargs[field.name] = SAMPLES[field.name]
        elif required:
            return "(needs non-string required fields; see the source)"
    try:
        instance = cls(**kwargs)
    except Exception as error:  # noqa: BLE001 - show why, don't crash the listing
        return f"(could not build an example: {error})"
    return f"name: {instance.name!r}\n    text: {instance.description!r}"


def describe(cls: type) -> str:
    own = own_fields(cls)
    arguments = [f for f in dataclasses.fields(cls) if f.init]
    name_derived = "name" not in {f.name for f in arguments}
    shared = [field_text(f) for f in arguments if f.name in OPTIONS]
    doc = inspect.getdoc(cls) or ""
    lines = [
        f"## {cls.__name__}"
        + ("  (name is derived: don't pass name=)" if name_derived else ""),
        f"  {cls.__name__}({', '.join(['*', *(field_text(f) for f in own)])})",
        f"  also takes, as every ability: {', '.join(shared)}",
    ]
    if doc:
        lines.append("  " + doc.replace("\n", "\n  "))
    lines.append("  example (string fields as <field>):\n    " + example(cls))
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "names", nargs="*", help="subclass names to show (default: all)"
    )
    names = parser.parse_args().names
    classes = subclasses()
    if names:
        by_name = {cls.__name__: cls for cls in classes}
        missing = [n for n in names if n not in by_name]
        if missing:
            print(f"unknown: {', '.join(missing)}. Known: {', '.join(by_name)}")
            return 1
        classes = [by_name[n] for n in names]
    print("\n\n".join(describe(cls) for cls in classes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
