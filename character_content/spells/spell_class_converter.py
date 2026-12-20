"""Turn spells' JSON into classes (model/content/class_spell.py): one class per spell, written into the module of its level in
character_content/spells/spell_classes/ (cantrips.py, level1.py, ...), from
the winning source's scraped record (the rules). Every spell the sources had
is a class since S.4 (Notes/combat-effects-plan/), so this is for a spell
scraped since: its class starts with the record's rules only, and its
usage_tags, target, improved description and combat effects are then written
in the class (the combat-effects script's `add` writes the effects through
convert()).

The class then is the spell's one source: SpellFactory uses it instead of
the JSON. The scraped source record stays, as the fallback the class
replaces and what a re-scrape is compared against.

Usage (from the repo root):
    python -m character_content.spells.spell_class_converter --name Fireball --name "Magic Missile"
    python -m character_content.spells.spell_class_converter --described   # every spell with combat effects
    python -m character_content.spells.spell_class_converter --level 3     # every level 3 spell
    python -m character_content.spells.spell_class_converter --all
    ... --dry-run     # print the classes, write nothing
    python -m character_content.spells.spell_class_converter --drift   # after a re-scrape
    python -m character_content.spells.spell_class_converter --accept Fireball   # once merged

Each class is stamped with the scraped record it was written from
(`converted_from`, a hash of the record). A re-scrape that changes the
record doesn't reach the class; --drift lists those classes and how their
rules now differ from the record, for a person to merge by hand, and
--accept stamps a class with its record as it is now.

A spell that already has a class is skipped: the class may have been edited
by hand since. Each class is checked once written: built by the factory, it
must give the same rules as the record did (and the combat effects it was
given), or every file is put back. The casting
time, range, components and duration are compared as what they mean
(SpellFields), not as text: the class writes them in the 2024 wording.

The combat-effects skill's script uses it as a library: convert() with
combat effects of its own writes a spell's class with those instead of its
record's, and set_combat_effects() gives a class that exists a
combat_effects() method (a new one, or in place of the one it has). Both
check what they wrote the same way, and put every file back if it's wrong.
"""

import argparse
import ast
import dataclasses
import enum
import importlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

import attr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from character_content.spells.spell_factory import DataSpell, SpellFactory  # noqa: E402
from model.content.class_spell import (  # noqa: E402
    ClassSpell,
    RecordStamp,
    SpellRules,
)
from model.content.spell_enums import School  # noqa: E402
from model.content.spell_fields import (  # noqa: E402
    CastingTime,
    Components,
    Duration,
    Range,
)
from rules.classes import CharacterClass  # noqa: E402
from rules.conditions import Condition  # noqa: E402
from rules.dice import Dice  # noqa: E402
from model.content.combat_area_text import read_combat_area  # noqa: E402
from model.content.combat_effect import CombatEffect  # noqa: E402

PACKAGE = "character_content.spells.spell_classes"
CLASSES_DIR = ROOT.joinpath(*PACKAGE.split("."))

# What the generated code can name, and where each comes from.
_IMPORTS = {
    "Ability": "rules.abilities",
    "CharacterClass": "rules.classes",
    "Condition": "rules.conditions",
    "CreatureSize": "rules.creatures",
    "DamageType": "rules.damage",
    "AreaShape": "model.content.spell_enums",
    "CastingTimeType": "model.content.spell_enums",
    "DurationType": "model.content.spell_enums",
    "RangeType": "model.content.spell_enums",
    "School": "model.content.spell_enums",
    "Area": "model.content.spell_fields",
    "CastingTime": "model.content.spell_fields",
    "Components": "model.content.spell_fields",
    "Duration": "model.content.spell_fields",
    "Range": "model.content.spell_fields",
    "ActionType": "model.content.action_type",
    "AreaCover": "model.content.combat_area",
    "AreaSight": "model.content.combat_area",
    "AreaTiming": "model.content.combat_area",
    "CombatArea": "model.content.combat_area",
    "CombatAreaShape": "model.content.combat_area",
    "CombatCondition": "model.content.combat_effect",
    "CombatDamage": "model.content.combat_effect",
    "CombatEffect": "model.content.combat_effect",
    "CombatHitPoints": "model.content.combat_effect",
    "CombatInstances": "model.content.combat_effect",
    "CombatTargets": "model.content.combat_effect",
    "EffectRoll": "model.content.combat_effect",
    "TurnEdge": "model.content.combat_effect",
    "TurnOf": "model.content.combat_effect",
    # A badge's modifiers (CombatCondition.modifiers).
    **{
        name: "model.content.combat_modifiers"
        for name in (
            "ArmorClass",
            "ArmorClassBase",
            "ArmorClassMinimum",
            "AtTurnEnd",
            "AtTurnStart",
            "AttackKind",
            "AttacksAgainst",
            "AutoFail",
            "ConditionImmunity",
            "CriticalHitsAgainst",
            "D20Bonus",
            "D20Mode",
            "D20Test",
            "DamageImmunity",
            "ExtraDamageFrom",
            "ExtraDamageOnHit",
            "HasConditions",
            "HitPointMaximum",
            "Movement",
            "Note",
            "Resistance",  # also the Resistance cantrip's class; see module_with
            "RollMode",
            "Size",
            "Speed",
            "Vision",
            "Vulnerability",
            "WhenHit",
            "WhoseTurn",
        )
    },
    "CombatTrigger": "model.content.combat_triggers",
    "TriggerAim": "model.content.combat_triggers",
    "TriggerEvent": "model.content.combat_triggers",
    "FeatureTarget": "model.content.feature",
    "Block": "model.content.feature_text",
    "Facts": "model.content.feature_text",
    "LevelTrack": "model.content.feature_text",
    "Option": "model.content.feature_text",
    "Paragraph": "model.content.feature_text",
    "Table": "model.content.feature_text",
    "CharacterView": "model.view",
    "ClassSpell": "model.content.class_spell",
    "SpellRules": "model.content.class_spell",
    "RecordStamp": "model.content.class_spell",
}
# Fields written positionally even though they have a default, as the
# hand-written code does: Option("Name", (blocks)), CombatDamage(dice, type,
# choices), Range(RangeType.FOOT, 60), Duration(DurationType.MINUTE, 1).
_POSITIONAL = {
    ("Option", "blocks"),
    ("CombatDamage", "choices"),
    ("CastingTime", "amount"),
    ("Range", "amount"),
    ("Duration", "amount"),
}
# Written all by keyword: ten strings in a row say nothing by position.
_BY_KEYWORD = {"SpellRules"}
# Text a model keeps as text but that names an enum member, written as the
# member: CombatCondition("Prone") is CombatCondition(Condition.PRONE). A
# badge's name ("Bless") stays text.
_AS_ENUM = {("CombatCondition", "name"): Condition}


class CannotConvert(ValueError):
    """A spell whose JSON says something the class's enums and dataclasses
    can't: two notes on its school, a class note the school's doesn't cover, a casting time SpellFields can't read,
    no components at all. It stays JSON until
    it's converted by hand."""


# Record keys with no field of their own: the 2014 source's "ritual" is
# read into the casting time (DataSpell.casting_time_spec).
_IGNORED_KEYS = {"ritual"}
_RULE_KEYS = {
    "name",
    "level",
    "school",
    "classes",
    "casting_time",
    "range",
    "components",
    "duration",
    "description",
    "source",
}


# ---------------------------------------------------------------------------
# Python source for values


def source_of(value) -> str:
    """`value` as Python source: attrs classes (the combat model) and
    dataclasses as constructor calls (required fields positional, the rest
    by keyword and only when not the default), enums by name, tuples and
    lists as such, dice as their text ("2d6 + 3", as content writes them:
    Notes/dice-object-plan.md, D1)."""
    if isinstance(value, Dice):
        return repr(str(value))
    if isinstance(value, enum.Enum):
        return f"{type(value).__name__}.{value.name}"
    fields = _fields_with_defaults(value)
    if fields is not None:
        name = type(value).__name__
        args = []
        for field_name, has_default, default in fields:
            item = getattr(value, field_name)
            enum_type = _AS_ENUM.get((name, field_name))
            if enum_type is not None and item in {m.value for m in enum_type}:
                item = enum_type(item)
            if name in _BY_KEYWORD:
                if not has_default or item != default:
                    args.append(f"{field_name}={source_of(item)}")
            elif not has_default or (name, field_name) in _POSITIONAL:
                if (
                    has_default
                    and item == default
                    and (name, field_name) in _POSITIONAL
                ):
                    continue
                args.append(source_of(item))
            elif item != default:
                args.append(f"{field_name}={source_of(item)}")
        return f"{name}({', '.join(args)})"
    if isinstance(value, tuple):
        if len(value) == 1:
            return f"({source_of(value[0])},)"
        return f"({', '.join(source_of(item) for item in value)})"
    if isinstance(value, list):
        return f"[{', '.join(source_of(item) for item in value)}]"
    if isinstance(value, str) and "\n" in value:
        lines = value.split("\n")
        parts = [repr(line + "\n") for line in lines[:-1]] + [repr(lines[-1])]
        return "(" + " ".join(part for part in parts if part != "''") + ")"
    return repr(value)


def _fields_with_defaults(value) -> list[tuple[str, bool, object]] | None:
    """(name, has a default, the default) for each field of `value`, an
    attrs class (the combat model) or a dataclass; None for anything else."""
    if attr.has(type(value)):
        found = []
        for a in attr.fields(type(value)):
            default = a.default
            if isinstance(default, attr.Factory):  # type: ignore[arg-type]
                default = default.factory()
            found.append((a.name, a.default is not attr.NOTHING, default))
        return found
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        found = []
        for f in dataclasses.fields(value):
            if f.default is not dataclasses.MISSING:
                found.append((f.name, True, f.default))
            elif f.default_factory is not dataclasses.MISSING:
                found.append((f.name, True, f.default_factory()))
            else:
                found.append((f.name, False, None))
        return found
    return None


def class_name(spell_name: str) -> str:
    """ "Tasha's Hideous Laughter" -> "TashasHideousLaughter"."""
    words = re.findall(r"[A-Za-z0-9]+", spell_name.replace("'", "").replace("’", ""))
    name = "".join(word[:1].upper() + word[1:] for word in words)
    if not name or name[0].isdigit():
        name = f"Spell{name}"
    return name


def module_name(level: int) -> str:
    """The SpellClasses module that holds the spells of `level`: where the
    classes of that level are, so a rename of the module follows. Raises when
    no module, or more than one, holds them."""
    modules = {
        spell_class.__module__.rpartition(".")[2]
        for spell_class in ClassSpell.all_classes()
        if spell_class.rules.level == level
    }
    if len(modules) != 1:
        raise ValueError(
            f"Level {level} spells are in {len(modules)} modules {sorted(modules)}:"
            " a level's classes all go in one module"
        )
    return modules.pop()


def module_path(spell_class: type[ClassSpell]) -> Path:
    """The file `spell_class` is written in."""
    return CLASSES_DIR / f"{spell_class.__module__.rpartition('.')[2]}.py"


def _natural_order(stem: str) -> list:
    """A sort key that counts as a person does: Level2 before Level10."""
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", stem)]


def class_source(spell: DataSpell, effects: Optional[list[CombatEffect]] = None) -> str:
    """The class for `spell`, a JSON spell; given `effects`, its
    combat_effects() gives those."""
    data = spell._data
    unknown = set(data) - _RULE_KEYS - _IGNORED_KEYS
    if unknown:
        raise ValueError(
            f"{spell.name}: record keys the converter can't keep: {unknown}"
        )
    if not spell._data.get("components"):
        raise CannotConvert(f"{spell.name}: the record has no components")
    school, classes, school_note = _school_and_classes(spell)
    rules = SpellRules(
        name=spell.name,
        level=spell.level,
        school=school,
        classes=classes,
        school_note=school_note,
        casting_time=_casting_time(spell),
        range=_field(spell, "range", Range, spell.range),
        components=_field(spell, "components", Components, spell.components),
        duration=_field(spell, "duration", Duration, spell.duration),
        source=spell.source,
        description=spell.description,
        usage_tags=tuple(spell.usage_tags),  # type: ignore[arg-type]
        target=spell.target,
        # Drafted from the text, for a person to check: the class keeps it
        # as fields from then on (Notes/explicit-attributes-plan.md).
        area=read_combat_area(spell.description, spell.range),
    )
    lines = [
        f"class {class_name(spell.name)}(ClassSpell):",
        f"    rules = {source_of(rules)}",
    ]
    stamp = stamp_for(spell.name)
    if stamp is not None:
        lines.append(f"    converted_from = {source_of(stamp)}")
    blocks = spell.improved_description
    if blocks is not None:
        lines += [
            "",
            "    @property",
            "    def improved_description(self) -> list[Block]:",
            f"        return {source_of(blocks)}",
        ]
    if effects is None:
        effects = spell.combat_effects()
    if effects is not None:
        lines += [""] + effects_method(effects)
    return "\n".join(lines) + "\n"


def effects_method(effects: list[CombatEffect]) -> list[str]:
    """The lines of a class's combat_effects() method giving `effects`."""
    return [
        "    def combat_effects(",
        "        self, character: CharacterView | None = None",
        "    ) -> list[CombatEffect]:",
        f"        return {source_of(effects)}",
    ]


def with_effects_method(text: str, class_name: str, effects: list[CombatEffect]) -> str:
    """`text`, a SpellClasses module, with the class `class_name`'s
    combat_effects() giving `effects`: the method it has is replaced (with
    any decorators), or a new one is added at the end of the class."""
    return with_class_member(
        text, class_name, "combat_effects", [""] + effects_method(effects)
    )


def with_stamp(text: str, class_name: str, stamp: RecordStamp) -> str:
    """`text` with the class `class_name`'s converted_from set to `stamp`:
    in place of the one it has, or right after its rules."""
    line = f"    converted_from = {source_of(stamp)}"
    return with_class_member(text, class_name, "converted_from", [line], "rules")


def with_class_member(
    text: str,
    class_name: str,
    member: str,
    lines_to_add: list[str],
    after: Optional[str] = None,
) -> str:
    """`text`, a SpellClasses module, with the class `class_name`'s method
    or attribute `member` replaced by `lines_to_add` (its decorators too).
    One it doesn't have is added after the member `after`, or at the end of
    the class. A leading "" in `lines_to_add` is the blank line before a new
    member; replacing one keeps the spacing it had."""
    tree = ast.parse(text)
    node = next(
        (n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == class_name),
        None,
    )
    if node is None:
        raise ValueError(f"The module has no class {class_name!r}")
    lines = text.splitlines()
    old = _member(node, member)
    if old is not None:
        decorators = getattr(old, "decorator_list", [])
        first = min([old.lineno] + [d.lineno for d in decorators])
        new = lines_to_add[1:] if lines_to_add[:1] == [""] else lines_to_add
        lines[first - 1 : old.end_lineno] = new
    else:
        anchor = _member(node, after) if after else None
        end = (anchor or node).end_lineno or node.lineno
        lines[end:end] = lines_to_add
    return "\n".join(lines) + "\n"


def _member(node: ast.ClassDef, name: Optional[str]) -> Optional[ast.stmt]:
    """The statement in the class body that defines `name`: a method, or an
    assignment to it."""
    for statement in node.body:
        if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if statement.name == name:
                return statement
        elif isinstance(statement, ast.Assign):
            if any(isinstance(t, ast.Name) and t.id == name for t in statement.targets):
                return statement
        elif isinstance(statement, ast.AnnAssign):
            if isinstance(statement.target, ast.Name) and statement.target.id == name:
                return statement
    return None


def _enum(spell, what: str, enum_type, value):
    try:
        return enum_type(value)
    except ValueError:
        raise CannotConvert(
            f"{spell.name}: {what} {value!r} isn't a {enum_type.__name__}"
        ) from None


_NOTED = re.compile(r"^(?P<base>[^()]*?)\s*\((?P<note>[^()]*)\)$")


def _split_note(text: str) -> tuple[str, str]:
    """ "Evocation (Dunamancy:Graviturgy)" -> ("Evocation", "Dunamancy:Graviturgy");
    text without one bracketed note at its end comes back whole, note ""."""
    found = _NOTED.match(text.strip())
    if found is None:
        return text.strip(), ""
    return found["base"], found["note"].strip()


def _note_parts(note: str) -> set[str]:
    """ "Dunamancy:Graviturgy" -> {"Dunamancy", "Graviturgy"}."""
    return {part.strip() for part in note.split(":") if part.strip()}


def _school_and_classes(spell) -> tuple[School, tuple[CharacterClass, ...], str]:
    """The school, the classes and the school note (Q15 of the combat-effects
    plan) of a record. Wildemount writes its Dunamancy on the school,
    "Evocation (Dunamancy:Graviturgy)", on a class, "Wizard (Dunamancy)", or
    both: the class is read as Wizard, and its note is the school note when
    the school has none (Sapping Sting). A note the school's doesn't cover,
    or a bracket that isn't a note ("(Ritual)"), can't be converted."""
    school_text, school_note = _split_note(_without_ritual(spell.school))
    if "(" in school_text:
        raise CannotConvert(
            f"{spell.name}: school {spell.school!r} has more than one note"
        )
    school = _enum(spell, "school", School, school_text)
    classes = []
    class_notes = set()
    for text in spell.classes:
        name, note = _split_note(text)
        classes.append(_enum(spell, "class", CharacterClass, name))
        if note:
            class_notes.add(note)
    if not school_note and len(class_notes) == 1:
        school_note = next(iter(class_notes))
    covered = _note_parts(school_note)
    for note in class_notes:
        if not _note_parts(note) <= covered:
            raise CannotConvert(
                f"{spell.name}: class note {note!r} isn't in the school's "
                f"{school_note!r}"
            )
    return school, tuple(dict.fromkeys(classes)), school_note


def _noted_meaning(spell) -> tuple[str, list[str], set[str]]:
    """A spell's school, its classes without their notes, and every note part
    the school and classes carry: what the parity check compares, since a
    class reads "Wizard (Dunamancy)" as Wizard and keeps the note on the
    school."""
    school, note = _split_note(_without_ritual(spell.school))
    parts = _note_parts(note)
    classes = []
    for text in spell.classes:
        name, class_note = _split_note(text)
        parts |= _note_parts(class_note)
        if name not in classes:
            classes.append(name)
    return school, classes, parts


def _casting_time(spell) -> CastingTime:
    """The record's casting time, a ritual also when only its "ritual" key or
    its school says so (DataSpell.casting_time_spec)."""
    _field(spell, "casting time", CastingTime, spell.casting_time)
    return spell.casting_time_spec


_RITUAL_BRACKET = re.compile(r"\s*\(\s*ritual\s*\)", re.IGNORECASE)


def _without_ritual(school: str) -> str:
    """ "Conjuration (Ritual) (Dunamancy)" -> "Conjuration (Dunamancy)": the
    ritual is the casting time's."""
    return _RITUAL_BRACKET.sub("", school).strip()


def _field(spell, what: str, field_type, text: str):
    """`text` read as a SpellFields dataclass."""
    try:
        return field_type.from_text(text)
    except ValueError:
        raise CannotConvert(f"{spell.name}: can't read the {what} {text!r}") from None


# ---------------------------------------------------------------------------
# Modules


def _module_docstring(level: int) -> str:
    what = "Cantrips" if level == 0 else f"Level {level} spells"
    return (
        f'"""{what} as classes (model/content/class_spell.py),\n'
        "which SpellFactory uses instead of their JSON records. Written by\n"
        "character_content/spells/spell_class_converter.py; edit them by hand from\n"
        'then on: each class is its spell\'s one source."""\n'
    )


def _names_used(text: str) -> set[str]:
    """The importable names the code in `text` uses: names, not words in its
    strings (a description that says "Range" needs no import)."""
    used = {node.id for node in ast.walk(ast.parse(text)) if isinstance(node, ast.Name)}
    return used & set(_IMPORTS)


def effect_import_lines(code: str, already: frozenset[str] = frozenset()) -> list[str]:
    """The "from <module> import <names>" lines for the importable names the
    code in `code` uses (CombatEffect, EffectRoll, Ability, ...), one per
    module, both sorted. Names in `already` are left out: the ones a file's
    fixed header imports itself."""
    by_module: dict[str, set[str]] = {}
    for name in _names_used(code) - already:
        by_module.setdefault(_IMPORTS[name], set()).add(name)
    return [
        f"from {module} import {', '.join(sorted(names))}"
        for module, names in sorted(by_module.items())
    ]


def add_to_module(path: Path, level: int, classes: dict[str, str]) -> str:
    """The module at `path` with `classes` ({class name: source}) added before
    its SPELLS list, its imports and SPELLS list brought up to date. What's
    there already, hand edits included, is kept."""
    text = (
        path.read_text(encoding="utf-8") if path.exists() else _module_docstring(level)
    )
    return module_with(text, classes)


def module_with(text: str, classes: dict[str, str]) -> str:
    """add_to_module() on a module's text. With no `classes`, the module's
    imports and SPELLS list brought up to date with what its code uses."""
    tree = ast.parse(text)
    existing = {node.name for node in tree.body if isinstance(node, ast.ClassDef)}
    clash = existing & set(classes)
    if clash:
        raise ValueError(f"The module already has class(es) {sorted(clash)}")
    lines = text.splitlines()
    # Drop the imports and the SPELLS list; they're written again below.
    drop: set[int] = set()
    kept_imports: dict[str, set[str]] = {}
    other_imports: list[str] = []
    for node in tree.body:
        span = range(node.lineno - 1, node.end_lineno or node.lineno)
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            kept_imports.setdefault(node.module, set()).update(
                alias.name for alias in node.names
            )
            drop.update(span)
        elif isinstance(node, ast.Import):
            other_imports.append("\n".join(lines[i] for i in span))
            drop.update(span)
        elif isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "SPELLS"
            for target in node.targets
        ):
            drop.update(span)
    body = "\n".join(line for i, line in enumerate(lines) if i not in drop)
    docstring_end = 0
    if tree.body and isinstance(tree.body[0], ast.Expr):
        docstring_end = tree.body[0].end_lineno or 0
    head = "\n".join(body.splitlines()[:docstring_end])
    rest = "\n".join(body.splitlines()[docstring_end:]).strip("\n")
    new_code = "\n\n\n".join(source.rstrip("\n") for source in classes.values())
    if new_code:
        rest = f"{rest}\n\n\n{new_code}" if rest else new_code
    # Not a name the module defines itself: the Resistance cantrip's class
    # isn't the Resistance modifier.
    for name in _names_used(rest) - existing - set(classes):
        kept_imports.setdefault(_IMPORTS[name], set()).add(name)
    import_lines = other_imports + [
        f"from {module} import {', '.join(sorted(names))}"
        for module, names in sorted(kept_imports.items())
    ]
    all_classes = sorted(existing | set(classes))
    spells = "SPELLS = [" + ", ".join(all_classes) + "]"
    return f"{head}\n\n" + "\n".join(import_lines) + f"\n\n\n{rest}\n\n\n{spells}\n"


def listed_classes(path: Path) -> list[str]:
    """The class names a level module's SPELLS list names, in its order;
    none for a module without one."""
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if (
            isinstance(node, ast.Assign)
            and any(
                isinstance(target, ast.Name) and target.id == "SPELLS"
                for target in node.targets
            )
            and isinstance(node.value, ast.List)
        ):
            return [elt.id for elt in node.value.elts if isinstance(elt, ast.Name)]
    return []


def package_init() -> str:
    """spell_classes/__init__.py: every level module there is, each class its
    SPELLS list names imported by its own name, and the classes by spell
    name for ClassSpell.named(). Refuses one class name in two modules."""
    modules = sorted(
        (path.stem for path in CLASSES_DIR.glob("*.py") if path.stem != "__init__"),
        key=_natural_order,
    )
    imports = "\n".join(f"from . import {stem}" for stem in modules)
    seen: dict[str, str] = {}
    class_imports = []
    for stem in modules:
        names = listed_classes(CLASSES_DIR / f"{stem}.py")
        for name in names:
            if name in seen:
                raise ValueError(f"The class {name} is in {seen[name]} and {stem}")
            seen[name] = stem
        if names:
            listed_names = "".join(f"    {name},\n" for name in sorted(names))
            class_imports.append(f"from .{stem} import (\n{listed_names})\n")
    # "(Cantrips, Level1, )" or "()": a tuple however many there are.
    listed = "".join(f"{stem}, " for stem in modules)
    return (
        '"""Every spell written as a class, one module per level. Import a\n'
        "spell's class by its name and make the spell from it:\n\n"
        "    from character_content.spells.spell_classes import Fireball\n\n"
        "    spell = Fireball()\n"
        "    Fireball.rules.level  # 3\n\n"
        "Code that starts from a spell's name as text (a build's grant, the UI,\n"
        'a saved fight) asks ClassSpell.named("Fireball"), or ClassSpell.find()\n'
        "for None when there is no class; ClassSpell.all_classes() lists them.\n"
        "SpellFactory uses the class instead of the spell's JSON record.\n\n"
        "Written by character_content/spells/spell_class_converter.py from each\n"
        "module's SPELLS list; a module it doesn't know is not listed. A class\n"
        "added by hand goes in its module's SPELLS list, and then here (the\n"
        'converter\'s package_init(); a test checks this file is current)."""\n\n'
        f"{imports}\n"
        + "".join(class_imports)
        + "from model.content.class_spell import ClassSpell\n\n"
        f"MODULES: tuple = ({listed})\n\n"
        "# Each class by its spell's name: what ClassSpell.named() reads.\n"
        "_BY_NAME: dict[str, type[ClassSpell]] = {}\n"
        "for _module in MODULES:\n"
        "    for _spell in _module.SPELLS:\n"
        "        if _spell.rules.name in _BY_NAME:\n"
        '            raise ValueError(f"Two classes for the spell {_spell.rules.name!r}")\n'
        "        _BY_NAME[_spell.rules.name] = _spell\n"
    )


# ---------------------------------------------------------------------------
# Companion files


# ---------------------------------------------------------------------------
# Checking


def differences(
    json_spell, class_spell, effects: Optional[list[CombatEffect]] = None
) -> list[str]:
    """Where the class says something else than the JSON did; given
    `effects`, its combat effects are checked against those instead."""
    checks = (
        "name",
        "level",
        "casting_time_spec",
        "range_spec",
        "components_spec",
        "duration_spec",
        "description",
        "source",
        "usage_tags",
        "target",
        "improved_description",
        "duration_seconds",
        "is_concentration",
        "is_ritual",
        "range_feet",
        "school_enum",
        "has_verbal",
        "has_somatic",
        "has_material",
        "material_description",
    )
    found = [
        f"{field}: JSON {getattr(json_spell, field)!r}, class {getattr(class_spell, field)!r}"
        for field in checks
        if getattr(json_spell, field) != getattr(class_spell, field)
    ]
    if _noted_meaning(json_spell) != _noted_meaning(class_spell):
        found.append(
            f"school and classes: JSON {json_spell.school!r} {json_spell.classes!r}, "
            f"class {class_spell.school!r} {class_spell.classes!r}"
        )
    wanted = json_spell.combat_effects() if effects is None else effects
    if wanted != class_spell.combat_effects():
        found.append("combat_effects differ")
    return found


# ---------------------------------------------------------------------------


_RAW_SOURCES: dict[str, dict] = {}


def scraped_record(name: str) -> Optional[tuple[str, dict]]:
    """The source path whose record SpellFactory uses for the spell, and
    that record as the scraped file has it, or
    None for a spell no source has. The files are read once."""
    for path in SpellFactory.json_paths:
        if path not in _RAW_SOURCES:
            with open(ROOT / path, encoding="utf-8") as f:
                _RAW_SOURCES[path] = json.load(f)
        if name in _RAW_SOURCES[path]:
            return path, _RAW_SOURCES[path][name]
    return None


def stamp_for(name: str) -> Optional[RecordStamp]:
    """The stamp of the spell's scraped record as it is now."""
    found = scraped_record(name)
    if found is None:
        return None
    path, record = found
    return RecordStamp.of(Path(path).name, record)


# ---------------------------------------------------------------------------
# Drift: a re-scrape that changed a converted spell's record


_NOT_RULES = ("usage_tags", "target", "improved_description", "combat_effects")


def drifted() -> list[tuple[str, str]]:
    """Each class whose stamp isn't its scraped record's as it is now, and
    why: the record changed (or another source wins now), it's gone, or the
    class has no stamp. A class with neither (homebrew) is fine."""
    found = []
    for spell_class in sorted(ClassSpell.all_classes(), key=lambda c: c.rules.name):
        name = spell_class.rules.name
        stamp, now = spell_class.converted_from, stamp_for(name)
        if stamp == now:
            continue
        if now is None:
            reason = f"its record in {stamp.source if stamp else '?'} is gone"
        elif stamp is None:
            reason = f"no converted_from stamp; its record is in {now.source}"
        elif stamp.source != now.source:
            reason = f"converted from {stamp.source}, but {now.source} wins now"
        else:
            reason = f"its record in {now.source} changed since it was converted"
        found.append((name, reason))
    return found


def drift_report(name: str) -> list[str]:
    """Where the spell's class and its scraped record now disagree on the
    rules (casting time, range and so on by meaning): what to merge by hand.
    What only the class says (tags, target, improved description,
    effects) isn't compared."""
    found = scraped_record(name)
    if found is None:
        return []
    record = DataSpell(dict(found[1]))
    return [
        difference
        for difference in differences(record, ClassSpell.named(name)())
        if not difference.startswith(_NOT_RULES)
    ]


def accept_records(names: list[str]) -> "Result":
    """Stamp each named class with its scraped record as it is now: after a
    person has merged what the record changed into the class (or decided
    the class is right as it is)."""
    unknown = sorted(name for name in names if ClassSpell.find(name) is None)
    if unknown:
        raise ValueError(f"No class for the spell(s) {unknown}")
    stamps = {name: stamp_for(name) for name in names}
    missing = sorted(name for name, stamp in stamps.items() if stamp is None)
    if missing:
        raise ValueError(f"No scraped record to stamp for {missing}")
    texts: dict[Path, str] = {}
    for name, stamp in stamps.items():
        spell_class = ClassSpell.named(name)
        path = module_path(spell_class)
        text = texts.get(path) or path.read_text(encoding="utf-8")
        texts[path] = with_stamp(text, spell_class.__name__, stamp)  # type: ignore[arg-type]
    texts = {path: module_with(text, {}) for path, text in texts.items()}

    def check(spell_classes: dict) -> list[str]:
        return [
            f"{name}: stamp not written"
            for name, stamp in stamps.items()
            if spell_classes[name].converted_from != stamp
        ]

    result = Result()
    result.problems, result.written = _write_checked(texts, check)
    if not result.problems:
        result.done = list(names)
    return result


def chosen(args) -> list[DataSpell]:
    data = SpellFactory._load_json()
    spells = [DataSpell(record) for record in data.values()]
    if args.name:
        unknown = set(args.name) - set(data)
        if unknown:
            sys.exit(f"Unknown spell(s): {sorted(unknown)}")
        spells = [s for s in spells if s.name in args.name]
    if args.described:
        spells = [s for s in spells if s.combat_effects() is not None]
    if args.level is not None:
        spells = [s for s in spells if s.level == args.level]
    return sorted(spells, key=lambda s: (s.level, s.name))


@dataclass
class Result:
    """What convert() or set_combat_effects() did: the spells it wrote, those
    it left as JSON and why, and what was wrong (then nothing was kept)."""

    done: list[str] = field(default_factory=list)
    left: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    written: list[Path] = field(default_factory=list)


def convert(
    spells: list[DataSpell],
    effects: Optional[dict[str, list[CombatEffect]]] = None,
) -> Result:
    """Write a class for each of `spells` (JSON spells without one) and
    check each gives what its JSON gave. A spell named in `effects` gets those combat
    effects instead of its record's, and is checked against them. A spell
    the classes can't say (CannotConvert) is left as JSON, in `left`."""
    effects = effects or {}
    result = Result()
    by_level: dict[int, dict[str, str]] = {}
    for spell in spells:
        try:
            source = class_source(spell, effects.get(spell.name))
        except CannotConvert as reason:
            result.left.append(str(reason))
            continue
        by_level.setdefault(spell.level, {})[class_name(spell.name)] = source
    todo = [s for s in spells if class_name(s.name) in by_level.get(s.level, {})]
    if not todo:
        return result

    texts = {}
    for level, classes in sorted(by_level.items()):
        path = CLASSES_DIR / f"{module_name(level)}.py"
        texts[path] = add_to_module(path, level, classes)

    def check(spell_classes: dict) -> list[str]:
        problems = []
        for spell in todo:
            made = spell_classes[spell.name]()
            found = differences(spell, made, effects.get(spell.name))
            problems += [f"{spell.name}: {d}" for d in found]
        return problems

    result.problems, result.written = _write_checked(texts, check, new_init=True)
    if result.problems:
        return result
    result.done = [spell.name for spell in todo]
    return result


def set_combat_effects(effects: dict[str, list[CombatEffect]]) -> Result:
    """Give each spell named in `effects`, which must have a class, a
    combat_effects() method returning those effects: in place of the one its
    class has, or a new one. Checked as convert() checks: if any class then
    gives something else, every file is put back."""
    unknown = sorted(name for name in effects if ClassSpell.find(name) is None)
    if unknown:
        raise ValueError(f"No class for the spell(s) {unknown}")
    texts: dict[Path, str] = {}
    for name, spell_effects in effects.items():
        spell_class = ClassSpell.named(name)
        path = module_path(spell_class)
        text = texts.get(path) or path.read_text(encoding="utf-8")
        texts[path] = with_effects_method(text, spell_class.__name__, spell_effects)
    texts = {path: module_with(text, {}) for path, text in texts.items()}

    def check(spell_classes: dict) -> list[str]:
        return [
            f"{name}: combat_effects differ"
            for name, wanted in effects.items()
            if spell_classes[name]().combat_effects() != wanted
        ]

    result = Result()
    result.problems, result.written = _write_checked(texts, check)
    if not result.problems:
        result.done = list(effects)
    return result


def _write_checked(
    texts: dict[Path, str],
    check: Callable[[dict], list[str]],
    new_init: bool = False,
) -> tuple[list[str], list[Path]]:
    """Write each module's new text (and, with `new_init`, the package's
    __init__.py listing the modules), format them with Black, import the
    package afresh and run `check` on its classes by name. On a problem, or a
    module that doesn't import, every file is put back as it was. Returns
    the problems and the files written."""
    before = {
        path: path.read_text(encoding="utf-8") for path in CLASSES_DIR.glob("*.py")
    }
    written = []
    for path, text in texts.items():
        path.write_text(text, encoding="utf-8", newline="\n")
        written.append(path)
    if new_init:
        init = CLASSES_DIR / "__init__.py"
        init.write_text(package_init(), encoding="utf-8", newline="\n")
        written.append(init)
    # Not check=True: a module Black can't parse fails the import below,
    # which puts the files back.
    subprocess.run([sys.executable, "-m", "black", "-q", *map(str, written)])
    _forget_classes()
    try:
        problems = check(importlib.import_module(PACKAGE)._BY_NAME)
    except Exception as error:  # a class that doesn't even import
        problems = [f"the classes don't import: {error!r}"]
    if problems:
        for path in written:
            if path in before:
                path.write_text(before[path], encoding="utf-8", newline="\n")
            else:
                path.unlink()
        _forget_classes()
    return problems, written


def _forget_classes() -> None:
    """Drop the imported SpellClasses modules, so the next import reads the
    files as they are now."""
    for name in [m for m in list(sys.modules) if m.startswith(PACKAGE)]:
        del sys.modules[name]


def _print_drift() -> int:
    found = drifted()
    for name, reason in found:
        print(f"{name}: {reason}")
        report = drift_report(name)
        for difference in report:
            print(f"    {difference}")
        if not report:
            print("    the rules still agree (by meaning); only the stamp is old")
    if found:
        print(
            f"{len(found)} class(es) to check: merge what changed into each"
            " class by hand, then --accept it"
        )
    else:
        print("Every class matches the record it was converted from.")
    return 1 if found else 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--name", action="append", help="repeatable")
    parser.add_argument("--level", type=int)
    parser.add_argument("--described", action="store_true")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--drift",
        action="store_true",
        help="list classes whose scraped record changed, and what to merge",
    )
    parser.add_argument(
        "--accept",
        action="append",
        metavar="SPELL",
        help="stamp the class with its record as it is now (repeatable)",
    )
    args = parser.parse_args()
    if args.drift:
        return _print_drift()
    if args.accept:
        result = accept_records(args.accept)
        for problem in result.problems:
            print("PROBLEM", problem)
        for name in result.done:
            print(f"{name}: stamped with its record as it is now")
        return 1 if result.problems else 0
    if not (args.name or args.described or args.level is not None or args.all):
        parser.error("say which spells: --name, --described, --level or --all")

    todo = [s for s in chosen(args) if ClassSpell.find(s.name) is None]
    skipped = len(chosen(args)) - len(todo)
    if skipped:
        print(f"{skipped} spell(s) have a class already: skipped")
    if not todo:
        print("Nothing to convert.")
        return 0
    if args.dry_run:
        count = 0
        for spell in todo:
            try:
                print(class_source(spell))
                count += 1
            except CannotConvert as reason:
                print("LEFT AS JSON", reason)
        print(f"{count} class(es), nothing written")
        return 0

    result = convert(todo)
    for reason in result.left:
        print("LEFT AS JSON", reason)
    if result.problems:
        for problem in result.problems:
            print("PROBLEM", problem)
        print("Nothing kept: the classes were taken back out.")
        return 1
    if not result.done:
        print("Nothing to convert.")
        return 0
    for path in result.written:
        print(f"wrote {path.relative_to(ROOT).as_posix()}")
    print(f"{len(result.done)} spell(s) converted and checked against their JSON")
    return 0


if __name__ == "__main__":
    sys.exit(main())
