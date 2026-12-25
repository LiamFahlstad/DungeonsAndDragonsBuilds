"""Imports only point down (Notes/done/engine-simplification-plan.md, section 2b;
the folders are Notes/done/folder-structure-plan.md's, ARCHITECTURE.md explains them).

Every project module belongs to a layer (LAYER_OF), and each layer may import
only the layers listed for it in MAY_IMPORT, all of them at or below it in
LAYER_ORDER. On top of that:

- Nothing uses `if TYPE_CHECKING:`. A circular import gets removed, not hidden.
- Nothing uses `typing.cast` or the sheet writer's `_as(...)` to get a
  concrete type back: the folder structure should hand out concrete types.
- A package's `__init__.py` holds only its docstring (campaigns/__init__.py,
  the campaign registry, excepted). A re-export makes importing one module of
  a package import all of it.

Each rule starts with an allowlist of today's offenders. Every refactor step
that cleans a file removes it from its list: a file that is on a list but
already clean fails the test too, so the lists can't go stale. An allowlist
entry ending in "/" covers every file in that folder.
"""

import ast
from pathlib import Path

import pytest
from tests._paths import REPO_ROOT

# All tests in this file walk and parse the entire repo. Group them on one
# xdist worker so they share the _parse_cache and don't redundantly re-parse.
pytestmark = pytest.mark.xdist_group("repo_scan")

REPO = REPO_ROOT
SKIPPED_DIRS = {
    ".claude",
    ".git",
    ".venv",
    "venv",
    "Output",
    "SourceTexts",
    "__pycache__",
}

# Module (dotted prefix) -> layer. The longest matching prefix wins, so a
# file can sit in a different layer than its folder (engine.records).
LAYER_OF = {
    "utils": "helpers",
    "rules": "rules",
    # What a spell, feature use or monster ability does in a fight, as data:
    # read by content and the simulator, knowing neither.
    "combat_effects": "combat_effects",
    "engine": "engine",
    # Plain records the whole engine shares; they import only rules/.
    "engine.records": "records",
    "content": "content",
    # The monster catalog: stat blocks that builds use for wild shapes and
    # companions. Data, not the combat engine.
    "content.monsters": "creatures",
    # What a build file subclasses: the builder, starting equipment, item
    # sheets. Build files (builds/) sit on it.
    "building": "building",
    "builds": "builds",
    "sheets": "sheets",
    # The Character Creator GUI: reads content and builds, writes build files.
    "character_creator": "character_creator",
    # The combat simulator, in layers of its own (Notes/done/folder-structure-plan.md,
    # Step 2.4): the log files' format and I/O at the bottom, then lasting
    # effects and the map, the encounters' definitions, the fight (which
    # rebuilds itself from its log), and the UI and tools on top.
    "combat": "combat",
    "combat.turns": "combat_names",
    "combat.logged_actions": "combat_names",
    "combat.statuses": "combat_names",
    "combat.logs": "combat_logs",
    "combat.lasting_effects": "lasting_effects",
    "combat.arena": "arena",
    "combat.encounters": "encounters",
    "combat.fight": "fight",
    # The headless simulator: a second user of the fight core, beside the UI.
    "combat.simulation": "simulation",
    # Each campaign's party and encounters, and the registry of them all
    # (campaigns/__init__.py). Only entry points and tools import a campaign.
    "campaigns": "campaigns",
    # Entry points and tooling may import anything.
    "run_build_groups": "apps",
    "run_character_creator": "apps",
    "run_character_creator_ui": "apps",
    "run_combat_simulator": "apps",
    "run_item_sheets": "apps",
    "run_monster_sheets": "apps",
    "tools": "apps",
    "tests": "apps",
}

_BELOW_BUILDS = {
    "rules",
    "helpers",
    "combat_effects",
    "records",
    "engine",
    "content",
    "creatures",
}

_BELOW_COMBAT = _BELOW_BUILDS | {"building", "builds", "sheets"}

MAY_IMPORT = {
    # utils/ is the bottom: helpers that know no D&D. rules/ sits on it.
    "helpers": {"helpers"},
    "rules": {"helpers", "rules"},
    "combat_effects": {"helpers", "rules", "combat_effects"},
    "records": {"helpers", "rules", "records"},
    "engine": {"rules", "helpers", "combat_effects", "records", "engine"},
    "content": {"rules", "helpers", "combat_effects", "records", "engine", "content"},
    "creatures": {
        "rules",
        "helpers",
        "combat_effects",
        "records",
        "engine",
        "creatures",
    },
    "building": _BELOW_BUILDS | {"building"},
    "builds": _BELOW_BUILDS | {"building", "builds", "sheets"},
    "sheets": _BELOW_BUILDS | {"building", "sheets"},
    "character_creator": _BELOW_COMBAT | {"character_creator"},
    "combat_names": _BELOW_COMBAT | {"combat_names"},
    "combat_logs": _BELOW_COMBAT | {"combat_names", "combat_logs"},
    "lasting_effects": _BELOW_COMBAT
    | {"combat_names", "combat_logs", "lasting_effects"},
    "arena": _BELOW_COMBAT
    | {"combat_names", "combat_logs", "lasting_effects", "arena"},
    "encounters": _BELOW_COMBAT
    | {"combat_names", "combat_logs", "lasting_effects", "arena", "encounters"},
    "campaigns": _BELOW_COMBAT | {"combat_names", "encounters", "campaigns"},
    "fight": _BELOW_COMBAT
    | {
        "combat_names",
        "combat_logs",
        "lasting_effects",
        "arena",
        "encounters",
        "fight",
    },
    "simulation": _BELOW_COMBAT
    | {
        "combat_names",
        "combat_logs",
        "lasting_effects",
        "arena",
        "encounters",
        "fight",
        "simulation",
    },
    "combat": _BELOW_COMBAT
    | {
        "combat_names",
        "combat_logs",
        "lasting_effects",
        "arena",
        "encounters",
        "fight",
        "combat",
    },
    "apps": set(LAYER_OF.values()),
}

# The layers from the bottom up. A layer imports only layers before it here
# (and itself); siblings such as content and creatures import neither.
LAYER_ORDER = (
    "helpers",
    "rules",
    "combat_effects",
    "records",
    "engine",
    "content",
    "creatures",
    "building",
    "sheets",
    "builds",
    "character_creator",
    "combat_names",
    "combat_logs",
    "lasting_effects",
    "arena",
    "encounters",
    "fight",
    "simulation",
    "combat",
    "campaigns",
    "apps",
)

# (file or folder/, layer it imports but shouldn't) - today's offenders.
LAYER_ALLOWLIST: set[tuple[str, str]] = set()

TYPE_CHECKING_ALLOWLIST: set[str] = set()

# Narrowing a value back to a concrete type (Steps 9 and 13 remove these).
CAST_ALLOWLIST: set[str] = set()
AS_ALLOWLIST: set[str] = set()

# Content that reads a character (features, items, tools, invocations) - all of
# content/ - reads it through engine.character.view.CharacterView, never the
# concrete Character.
CONTENT_READERS = ("content/",)
CHARACTER_IMPORT_ALLOWLIST: set[str] = set()


def _project_files():
    for path in sorted(REPO.rglob("*.py")):
        relative = path.relative_to(REPO)
        if SKIPPED_DIRS.isdisjoint(relative.parts[:-1]):
            yield relative.as_posix(), path


_parse_cache: dict[Path, ast.AST] = {}


def _parse(path: Path) -> ast.AST:
    if path not in _parse_cache:
        _parse_cache[path] = ast.parse(
            path.read_text(encoding="utf-8", errors="ignore")
        )
    return _parse_cache[path]


def _module_name(relative_path: str) -> str:
    """The dotted name of a project file: engine/ledger/skills.py is engine.ledger.skills,
    and a package's __init__.py is the package itself."""
    parts = relative_path.removesuffix(".py").split("/")
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _layer(module: str) -> str | None:
    """The layer of a dotted module name, or None if it isn't ours (stdlib,
    third-party)."""
    best = None
    for prefix in LAYER_OF:
        if module == prefix or module.startswith(prefix + "."):
            if best is None or len(prefix) > len(best):
                best = prefix
    return LAYER_OF[best] if best is not None else None


def _is_module(dotted: str) -> bool:
    path = REPO.joinpath(*dotted.split("."))
    return path.with_suffix(".py").exists() or path.is_dir()


def _imported_modules(tree: ast.AST, own_module: str, is_package: bool) -> set[str]:
    """Every module imported anywhere in the file (also inside functions),
    as a dotted name. `from X import Y` counts as importing X.Y when Y is a
    module, so `from presentation import html` lands in Html's layer."""
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                package = own_module.split(".")
                if not is_package:
                    package = package[:-1]
                package = package[: len(package) - (node.level - 1)]
                base = ".".join([*package, base] if base else package)
            for alias in node.names:
                candidate = f"{base}.{alias.name}"
                modules.add(candidate if _is_module(candidate) else base)
    return modules


def _check_allowlist(offenders: set, allowlist: set, rule: str) -> None:
    new = sorted(offenders - allowlist)
    stale = sorted(allowlist - offenders)
    assert not new, f"{rule}: new offenders {new}"
    assert (
        not stale
    ), f"{rule}: these are clean now, remove them from the allowlist: {stale}"


def test_layers_point_down_in_their_order():
    assert set(LAYER_ORDER) == set(MAY_IMPORT) == set(LAYER_OF.values())
    upward = {
        (layer, allowed)
        for layer, allowed_layers in MAY_IMPORT.items()
        for allowed in allowed_layers
        if LAYER_ORDER.index(allowed) > LAYER_ORDER.index(layer)
    }
    assert not upward, f"MAY_IMPORT lets these import a layer above them: {upward}"


# Package __init__.py files that hold code today, all of them re-exports
# (Step 10 of Notes/done/folder-structure-plan.md); a folder entry covers every
# __init__.py under it. The list may only shrink.
INIT_CODE_ALLOWLIST: set[str] = {
    "combat/ui/__init__.py",
    "content/items/armor/__init__.py",
    "content/items/gear/__init__.py",
    "content/items/weapons/__init__.py",
    "content/spells/__init__.py",
    "content/spells/spell_classes/__init__.py",
    "content/spells/spell_factory/__init__.py",
    "engine/creatures/monster_abilities/__init__.py",
}
# The one __init__.py that is code by design: the campaign registry.
INIT_WITH_CODE = ("campaigns/__init__.py",)


def _holds_more_than_a_docstring(tree: ast.Module) -> bool:
    body = tree.body
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
    ):
        body = body[1:]
    return bool(body)


def test_package_inits_hold_only_a_docstring():
    offenders = set()
    for name, path in _project_files():
        if not name.endswith("__init__.py") or name in INIT_WITH_CODE:
            continue
        tree = _parse(path)
        assert isinstance(tree, ast.Module)
        if _holds_more_than_a_docstring(tree):
            folder = next(
                (
                    entry
                    for entry in INIT_CODE_ALLOWLIST
                    if entry.endswith("/") and name.startswith(entry)
                ),
                name,
            )
            offenders.add(folder)
    _check_allowlist(offenders, INIT_CODE_ALLOWLIST, "__init__.py holds code")


def test_every_project_file_has_a_layer():
    """A new top-level folder or script must be placed in LAYER_OF, or its
    imports would go unchecked."""
    unplaced = [
        name for name, _ in _project_files() if _layer(_module_name(name)) is None
    ]
    assert not unplaced, f"Add these to LAYER_OF: {unplaced}"


def test_imports_point_down():
    offenders: set[tuple[str, str]] = set()
    for name, path in _project_files():
        own_module = _module_name(name)
        own_layer = _layer(own_module)
        assert own_layer is not None
        allowed = MAY_IMPORT[own_layer]
        imported = _imported_modules(
            _parse(path), own_module, is_package=name.endswith("__init__.py")
        )
        for module in imported:
            layer = _layer(module)
            if layer is not None and layer not in allowed:
                offenders.add((name, layer))

    collapsed = {(_allowlist_key(name, layer), layer) for name, layer in offenders}
    _check_allowlist(collapsed, LAYER_ALLOWLIST, "Layer imports")


def _allowlist_key(name: str, layer: str) -> str:
    """The folder entry that covers this offender, if there is one, so the
    stale check compares like with like; otherwise the file itself."""
    for entry, entry_layer in LAYER_ALLOWLIST:
        if entry_layer == layer and entry.endswith("/") and name.startswith(entry):
            return entry
    return name


def test_no_type_checking_blocks():
    offenders = set()
    for name, path in _project_files():
        source = path.read_text(encoding="utf-8", errors="ignore")
        # Cheap text filter first: the repo has big generated files.
        if "TYPE_CHECKING" in source and _uses_type_checking(_parse(path)):
            offenders.add(name)
    _check_allowlist(offenders, TYPE_CHECKING_ALLOWLIST, "TYPE_CHECKING")


def _uses_type_checking(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id == "TYPE_CHECKING":
            return True
        if isinstance(node, ast.Attribute) and node.attr == "TYPE_CHECKING":
            return True
        if isinstance(node, ast.ImportFrom) and any(
            alias.name == "TYPE_CHECKING" for alias in node.names
        ):
            return True
    return False


def test_content_reads_character_through_view():
    offenders = set()
    for name, path in _project_files():
        if not name.startswith(CONTENT_READERS):
            continue
        imported = _imported_modules(
            _parse(path), _module_name(name), is_package=name.endswith("__init__.py")
        )
        if "engine.character.character" in imported:
            offenders.add(name)
    _check_allowlist(
        offenders, CHARACTER_IMPORT_ALLOWLIST, "engine.character.character in content"
    )


# The Ledger's parts record facts typed with rules/ and engine.records types
# only - never a content object - so they need no content type to name. Every
# module in engine/ledger/ is a part, except the Ledger that holds them and the
# LedgerWriter that writes into it.
LEDGER_DIR = REPO / "engine" / "ledger"
NOT_LEDGER_PARTS = {"ledger", "ledger_writer"}
LEDGER_PART_MAY_IMPORT = (
    "rules",
    "engine.records",
    "engine.character.view",
    "engine.ledger.bonuses",
)


def _ledger_parts() -> list[str]:
    return sorted(
        path.stem
        for path in LEDGER_DIR.glob("*.py")
        if path.stem not in NOT_LEDGER_PARTS
    )


def test_ledger_parts_record_facts_only():
    offenders = []
    parts = _ledger_parts()
    assert "skills" in parts and "bonuses" in parts, parts
    for part in parts:
        name = f"engine/ledger/{part}.py"
        path = REPO / name
        imported = _imported_modules(_parse(path), _module_name(name), is_package=False)
        for module in imported:
            if _layer(module) is None:
                continue  # stdlib or third-party
            if not any(
                module == allowed or module.startswith(allowed + ".")
                for allowed in LEDGER_PART_MAY_IMPORT
            ):
                offenders.append((name, module))
    assert (
        not offenders
    ), f"Ledger parts may import only {LEDGER_PART_MAY_IMPORT}: {offenders}"


def test_no_cast():
    offenders = set()
    for name, path in _project_files():
        source = path.read_text(encoding="utf-8", errors="ignore")
        if "cast" in source and _uses_cast(_parse(path)):
            offenders.add(name)
    _check_allowlist(offenders, CAST_ALLOWLIST, "typing.cast")


def _uses_cast(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "typing":
            if any(alias.name == "cast" for alias in node.names):
                return True
        if isinstance(node, ast.Attribute) and node.attr == "cast":
            if isinstance(node.value, ast.Name) and node.value.id == "typing":
                return True
    return False


def test_no_as_narrowing():
    offenders = set()
    for name, path in _project_files():
        source = path.read_text(encoding="utf-8", errors="ignore")
        if "_as" in source and _uses_as(_parse(path)):
            offenders.add(name)
    _check_allowlist(offenders, AS_ALLOWLIST, "_as(...) narrowing")


def _uses_as(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "_as":
            return True
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "_as":
                return True
    return False
