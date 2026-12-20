"""Every place the app finds code or files by looking instead of by being
told, with why it's there (Notes/explicit-over-implicit-plan.md, Step 1).

What exists is a list in code: a module's SPELLS, the campaigns'
CAMPAIGNS. Discovery hides that list in a folder or a naming rule, so a
typo or a missing suffix drops something without a message, and neither
pyright nor the IDE sees it. This test finds every discovery call in the
app's folders, tools/ and the run_*.py entry points, by the dotted function
or class it's in and its kind, and compares them with SITES. A new one fails
here until it's listed; one that's gone fails until its entry goes.

The kinds:
- "pkgutil": any pkgutil call (iter_modules, walk_packages);
- "import_module": importlib.import_module or __import__ with a name that
  isn't a literal string;
- "getmembers": inspect.getmembers;
- "vars": vars(x), which lists what an object (often a module) defines;
- "__subclasses__": cls.__subclasses__();
- "getsource": inspect.getsource / getsourcelines, reading code as text;
- "folder listing": .glob, .rglob, .iterdir, os.listdir, os.scandir,
  os.walk, glob.glob, glob.iglob;
- "import *": from x import *.

Each entry says why it's there:
- "stays: <why>": a scan of saved files the app owns (logs, archives,
  output pages) or reflection that's generic by design;
- "step N": a site that step of the plan replaces with an explicit list.

Don't add a "step" entry for new code: list what exists in the module that
owns it and import that list. Tests may scan the source (through
tests/_source_sweep.py), so tests/ isn't swept."""

import ast

from tests._paths import REPO_ROOT

FOLDERS = (
    "utils",
    "rules",
    "combat_effects",
    "engine",
    "content",
    "building",
    "builds",
    "sheets",
    "character_creator",
    "combat",
    "campaigns",
    "tools",
)

KINDS = ("stays: ", "step ")

# Calls named in full, after resolving `from x import y` and `import x as y`.
CALL_KINDS = {
    "inspect.getmembers": "getmembers",
    "inspect.getsource": "getsource",
    "inspect.getsourcelines": "getsource",
    "vars": "vars",
    "os.listdir": "folder listing",
    "os.scandir": "folder listing",
    "os.walk": "folder listing",
    "glob.glob": "folder listing",
    "glob.iglob": "folder listing",
}
# Methods, whatever they're called on (a Path, a class).
METHOD_KINDS = {
    "glob": "folder listing",
    "rglob": "folder listing",
    "iterdir": "folder listing",
    "__subclasses__": "__subclasses__",
}
DYNAMIC_IMPORTS = ("importlib.import_module", "__import__")

_REGISTRY = "character_creator/registry.py"
_SAVED_FILES = "stays: lists files the app saved, not code"

# (file, dotted scope, kind): why it's there.
SITES: dict[tuple[str, str, str], str] = {
    # Saved files the app owns.
    ("combat/fight/stats.py", "long_rest_archives", "folder listing"): _SAVED_FILES,
    (
        "combat/logs/files.py",
        "BrokenLogError.__init__",
        "folder listing",
    ): _SAVED_FILES,
    (
        "run_character_creator.py",
        "remove_stale_character_folders",
        "folder listing",
    ): _SAVED_FILES,
    (
        "sheets/character_sheet_writers.py",
        "HtmlCharacterSheetWriter._remove_stale_pages",
        "folder listing",
    ): _SAVED_FILES,
    (
        "tools/prepare_encounters.py",
        "logs_without_encounter",
        "folder listing",
    ): _SAVED_FILES,
    (
        "tools/spell_class_converter.py",
        "_write_checked",
        "import_module",
    ): "stays: re-imports its own package (PACKAGE) by its fixed name after rewriting it",
    # Step 2: builds and item sheets.
    ("run_character_creator.py", "ExampleSelector.builds", "getmembers"): "step 2",
    ("run_character_creator.py", "ExampleSelector.builds", "import_module"): "step 2",
    ("run_character_creator.py", "ExampleSelector.builds", "pkgutil"): "step 2",
    ("run_item_sheets.py", "<module>", "getmembers"): "step 2",
    ("run_item_sheets.py", "<module>", "import_module"): "step 2",
    ("run_item_sheets.py", "<module>", "pkgutil"): "step 2",
    # Step 3: monsters, and generators that write what they know.
    ("content/monsters/__init__.py", "<module>", "import *"): "step 3",
    **{
        (f"content/monsters/cr_{tier}/__init__.py", "<module>", "import *"): "step 3"
        for tier in (*range(26), 30)
    },
    ("content/monsters/catalog.py", "catalog_monsters", "import_module"): "step 3",
    ("content/monsters/catalog.py", "stat_block_classes", "getmembers"): "step 3",
    ("tools/monsters/monster_stats.py", "extract_module", "import_module"): "step 3",
    ("tools/spell_class_converter.py", "package_init", "folder listing"): "step 3",
    ("tools/spell_class_converter.py", "_write_checked", "folder listing"): "step 3",
    # Step 4: species and choice lists.
    (_REGISTRY, "Registry.concrete_subclasses", "import_module"): "step 4",
    # Step 6: the Creator reads entries, not names.
    (_REGISTRY, "_modules_in", "folder listing"): "step 6",
    (_REGISTRY, "_modules_in", "import_module"): "step 6",
    (_REGISTRY, "_modules_under", "folder listing"): "step 6",
    (_REGISTRY, "_modules_under", "import_module"): "step 6",
    (_REGISTRY, "_classes_defined_in", "vars"): "step 6",
    (_REGISTRY, "Registry.name_to_import.add_classes_of", "vars"): "step 6",
    ("character_creator/ui.py", "_instantiate_from_expr", "import_module"): "step 6",
    # Step 7: the handouts read the class catalog.
    (
        "tools/scrapers/generate_class_handouts.py",
        "collect_features",
        "getmembers",
    ): "step 7",
    (
        "tools/scrapers/generate_class_handouts.py",
        "collect_features",
        "import_module",
    ): "step 7",
    (
        "tools/scrapers/generate_class_handouts.py",
        "feature_module",
        "folder listing",
    ): "step 7",
    # Step 8: declare what the Creator infers (CS-032).
    (_REGISTRY, "Registry.enum_param_hints", "getsource"): "step 8",
    (_REGISTRY, "Registry.skill_pool_hints", "getsource"): "step 8",
    (_REGISTRY, "_imported_modules", "import_module"): "step 8",
    (_REGISTRY, "_parse_module", "getsource"): "step 8",
    (_REGISTRY, "_skill_constants_in_source", "getsource"): "step 8",
}


def _aliases(tree: ast.AST) -> dict[str, str]:
    """Local name -> full dotted name, for every import in the file."""
    aliases = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname:
                    aliases[alias.asname] = alias.name
        elif isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                aliases[alias.asname or alias.name] = f"{node.module}.{alias.name}"
    return aliases


def _call_name(func: ast.expr, aliases: dict[str, str]) -> str | None:
    if isinstance(func, ast.Name):
        return aliases.get(func.id, func.id)
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        return f"{aliases.get(func.value.id, func.value.id)}.{func.attr}"
    return None


def _is_literal_text(node: ast.expr) -> bool:
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def _kind_of_call(node: ast.Call, aliases: dict[str, str]) -> str | None:
    name = _call_name(node.func, aliases)
    if name is not None:
        if name.startswith("pkgutil."):
            return "pkgutil"
        if name in DYNAMIC_IMPORTS:
            return (
                None
                if node.args and _is_literal_text(node.args[0])
                else "import_module"
            )
        if name in CALL_KINDS and (name != "vars" or node.args):
            return CALL_KINDS[name]
    if isinstance(node.func, ast.Attribute):
        return METHOD_KINDS.get(node.func.attr)
    return None


def _sites_in(tree: ast.AST) -> set[tuple[str, str]]:
    """(dotted class/function scope, kind) of each discovery site."""
    aliases = _aliases(tree)
    found: set[tuple[str, str]] = set()
    stack: list[str] = []

    def scope() -> str:
        return ".".join(stack) or "<module>"

    class Visitor(ast.NodeVisitor):
        def _visit_named(
            self, node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef
        ):
            stack.append(node.name)
            self.generic_visit(node)
            stack.pop()

        def visit_FunctionDef(self, node: ast.FunctionDef):
            self._visit_named(node)

        def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
            self._visit_named(node)

        def visit_ClassDef(self, node: ast.ClassDef):
            self._visit_named(node)

        def visit_ImportFrom(self, node: ast.ImportFrom):
            if any(alias.name == "*" for alias in node.names):
                found.add((scope(), "import *"))

        def visit_Call(self, node: ast.Call):
            kind = _kind_of_call(node, aliases)
            if kind is not None:
                found.add((scope(), kind))
            self.generic_visit(node)

    Visitor().visit(tree)
    return found


def _swept_files():
    for folder in FOLDERS:
        yield from sorted((REPO_ROOT / folder).rglob("*.py"))
    yield from sorted(REPO_ROOT.glob("run_*.py"))


def _sites_in_source(source: str, file: str) -> set[tuple[str, str, str]]:
    return {(file, scope, kind) for scope, kind in _sites_in(ast.parse(source))}


def _sites() -> set[tuple[str, str, str]]:
    found = set()
    for path in _swept_files():
        file = path.relative_to(REPO_ROOT).as_posix()
        found |= _sites_in_source(path.read_text(encoding="utf-8"), file)
    return found


def test_every_site_is_listed():
    new = sorted(_sites() - SITES.keys())
    assert not new, (
        "These find code or files by looking instead of reading a list, but"
        " aren't in SITES. List what exists in the module that owns it and"
        " import that list (Notes/explicit-over-implicit-plan.md); list the"
        f" site only if it scans saved files the app owns: {new}"
    )


def test_every_listed_site_is_still_there():
    gone = sorted(SITES.keys() - _sites())
    assert not gone, f"These sites are gone; take them out of SITES: {gone}"


def test_every_entry_says_why():
    bad = {key: why for key, why in SITES.items() if not why.startswith(KINDS)}
    assert not bad, f"Each entry starts with one of {KINDS}: {bad}"


PLANTED = """
import importlib
import inspect
import os
import pkgutil
from glob import glob
from importlib import import_module as load
from inspect import getsource
from pathlib import Path
from x import *


def walks(package):
    return list(pkgutil.iter_modules(package.__path__))


class Finder:
    def imports(self, name):
        return load(name)

    def literal_import_is_not_discovery(self):
        return importlib.import_module("fixed.name"), vars()

    def members(self, module):
        return inspect.getmembers(module) + list(vars(module))

    def children(self, cls):
        return cls.__subclasses__()

    def text(self, cls):
        return getsource(cls)

    def files(self, folder: Path):
        return [*folder.glob("*.py"), *folder.rglob("*"), *folder.iterdir()]

    def more_files(self):
        return os.listdir(".") + glob("*")
"""


def test_each_kind_is_found_in_a_planted_file():
    assert _sites_in_source(PLANTED, "planted.py") == {
        ("planted.py", "<module>", "import *"),
        ("planted.py", "walks", "pkgutil"),
        ("planted.py", "Finder.imports", "import_module"),
        ("planted.py", "Finder.members", "getmembers"),
        ("planted.py", "Finder.members", "vars"),
        ("planted.py", "Finder.children", "__subclasses__"),
        ("planted.py", "Finder.text", "getsource"),
        ("planted.py", "Finder.files", "folder listing"),
        ("planted.py", "Finder.more_files", "folder listing"),
    }
