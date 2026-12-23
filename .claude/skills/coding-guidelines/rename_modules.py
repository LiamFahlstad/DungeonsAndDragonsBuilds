"""Rename Python package folders and modules to their PEP 8 names, and every reference to them.

The reviewed map beside this script (rename_map.json) lists the renames still to do, keyed by
where each folder or module is now ("Core/Dice.py": "dice.py"), and the renames already done
(old path: new path). `apply` takes the entries a selection names and, in one run:

1. moves each one with `git mv`, through a temporary name when only the case changes, so
   Windows and `git log --follow` see the rename;
2. rewrites every .py file with libcst: imports (absolute and relative), the uses of a module
   imported by name (`from Core import Dice` ... `Dice.roll()`), and module paths in strings
   and comments;
3. rewrites module paths (`Core.Dice`, `Core/Dice.py`, `from Core import Dice`) in Markdown,
   config, JSON and scripts;
4. reports what is left for a person to check.

    python .claude/skills/coding-guidelines/rename_modules.py make-map [--update]
    python .claude/skills/coding-guidelines/rename_modules.py check
    python .claude/skills/coding-guidelines/rename_modules.py apply --tree Core --dry-run
    python .claude/skills/coding-guidelines/rename_modules.py apply --shallow CharacterContent \\
        --tree CharacterContent/Spells
    python .claude/skills/coding-guidelines/rename_modules.py report [--tree core]

`--tree P` selects P and everything below it, `--shallow P` selects P and the modules directly
in it (not its subfolders); `.` is the repo root. `apply` stops when a file it would touch has
uncommitted changes: `--allow-dirty` rewrites it anyway, `--skip-dirty` leaves its text alone
(another session's work in progress) and lists it. Notes/done/naming-convention-plan.md has the
convention and the order of the areas.
"""

import argparse
import ast
import difflib
import fnmatch
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from types import ModuleType

import libcst as cst
from libcst.helpers import get_full_name_for_node
from libcst.metadata import (
    Assignment,
    MetadataWrapper,
    ParentNodeProvider,
    Scope,
    ScopeProvider,
)

REPO = Path(__file__).resolve().parents[3]
MAP_FILE = Path(__file__).with_name("rename_map.json")

# Never read or rewritten: other checkouts, frozen commits, caches, generated output.
SKIPPED_PREFIXES = (".git/", ".claude/worktrees/", ".claude/commit-plans/", "Output/")
# Read but never rewritten: they name the old paths on purpose.
NOT_REWRITTEN = {
    ".claude/skills/coding-guidelines/rename_modules.py",
    ".claude/skills/coding-guidelines/rename_map.json",
    "Notes/done/naming-convention-plan.md",
}
# Shared logs other agents write through their scripts: rewritten under the same lock.
LOCKED_LOGS = {"Notes/discovered-issues.md", "Notes/code-smells.md"}
# Folders whose modules are named by tools (pytest) or are scripts, not packages.
NOT_IN_MAP = (".claude/", "tests/")

TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".json",
    ".ini",
    ".toml",
    ".cfg",
    ".sh",
    ".ps1",
    ".bat",
    ".yml",
    ".yaml",
    ".html",
    ".css",
    ".js",
}
PEP8_NAME = re.compile(r"[a-z_][a-z0-9_]*")
WORD_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")

# A path in text: words joined by "." "/" or "\". A word may end in a tier glob ("CR_*",
# "CR_<n>"), which is rewritten when every folder it matches is renamed the same way.
SEGMENT = r"[A-Za-z_][\w-]*?(?:(?<=_)\*|<\w+>)?(?![\w-])"
PATH_TEXT = re.compile(rf"(?<![\w-]){SEGMENT}(?:[./\\]{SEGMENT})*[/\\]?")
RELATIVE_PREFIX = re.compile(r"(?:^|[^\w.])\.{1,2}[/\\]$")
SEPARATOR = re.compile(r"([./\\])")
GLOB_SEGMENT = re.compile(r"[A-Za-z_]\w*?(?:(?<=_)\*|<\w+>)")
PLACEHOLDER = re.compile(r"<\w+>")
# Import statements written in text (Markdown code, docstrings).
IMPORT_TEXT = re.compile(
    r"\bfrom (?P<module>[A-Za-z_][\w.]*) import (?P<names>[A-Za-z_]\w*(?:, *[A-Za-z_]\w*)*)"
    r"|\bimport (?P<plain>[A-Za-z_][\w.]*)"
)
# Code that finds modules or files by name, for the report.
LOADS_BY_NAME = re.compile(
    r"import_module\(|__import__\(|\.r?glob\(|\.stem\b|__module__"
)


# ---------------------------------------------------------------------------- names


def snake_case(name: str) -> str:
    """The PEP 8 spelling of a CamelCase name: `CombatUIQt` -> `combat_ui_qt`.

    Acronyms that run into a number or another capital (`DnD2024`) come out wrong
    (`dn_d2024`); the map is reviewed by hand for those.
    """
    return re.sub(r"_+", "_", WORD_BOUNDARY.sub("_", name)).lower()


def stem(name: str) -> str:
    return name[: -len(".py")] if name.endswith(".py") else name


def is_pep8(name: str) -> bool:
    return PEP8_NAME.fullmatch(stem(name)) is not None


def parent_of(path: str) -> str:
    return path.rpartition("/")[0]


def last_name(path: str) -> str:
    return path.rpartition("/")[2]


def dotted_of(path: str) -> str:
    """The import name of a module or package path: `Core/Dice.py` -> `Core.Dice`."""
    path = stem(path)
    if path.endswith("/__init__") or path == "__init__":
        path = parent_of(path)
    return path.replace("/", ".")


# ---------------------------------------------------------------------------- the repo


def repo_files() -> list[str]:
    """Every tracked or untracked, not ignored file that exists, outside the skipped places."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=REPO,
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8")
    files = []
    for path in sorted(set(listed.split("\0"))):
        if not path or path.startswith(SKIPPED_PREFIXES) or "__pycache__/" in path:
            continue
        if (REPO / path).is_file():
            files.append(path)
    return files


def dirty_files() -> set[str]:
    """Files with uncommitted changes or untracked, as `git status` names them."""
    status = subprocess.run(
        ["git", "status", "--porcelain", "-z", "--untracked-files=all"],
        cwd=REPO,
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8")
    dirty = set()
    entries = iter(status.split("\0"))
    for entry in entries:
        if not entry:
            continue
        dirty.add(entry[3:])
        if entry[0] == "R":  # a rename names its source next
            dirty.add(next(entries, ""))
    return dirty


def python_paths(files: list[str]) -> dict[str, str]:
    """Each module's and package's import name, mapped to its file or folder path."""
    paths: dict[str, str] = {}
    for path in files:
        if not path.endswith(".py") or path.startswith(".claude/"):
            continue
        paths[dotted_of(path)] = (
            parent_of(path) if path.endswith("__init__.py") else path
        )
        folder = parent_of(path)
        while folder:
            paths.setdefault(dotted_of(folder), folder)
            folder = parent_of(folder)
    return {
        name: path for name, path in paths.items() if name.isidentifier() or "." in name
    }


def names_bound_by_inits(files: list[str]) -> dict[str, set[str]]:
    """The names each package's __init__.py binds itself, by package import name.

    `from Package import Name` gets what __init__ binds before a submodule of that name:
    after `from .DataSpell import DataSpell` in SpellFactory/__init__.py, `from SpellFactory
    import DataSpell` is the class, and renaming the module mustn't rename it.
    """
    bound: dict[str, set[str]] = {}
    for path in files:
        if not path.endswith("__init__.py") or path.startswith(".claude/"):
            continue
        names = set()
        for statement in ast.parse((REPO / path).read_text(encoding="utf-8")).body:
            if isinstance(statement, ast.ImportFrom) and statement.module:
                names.update(alias.asname or alias.name for alias in statement.names)
            elif isinstance(
                statement, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                names.add(statement.name)
            elif isinstance(statement, ast.Assign):
                names.update(
                    target.id
                    for target in statement.targets
                    if isinstance(target, ast.Name)
                )
            elif isinstance(statement, ast.AnnAssign) and isinstance(
                statement.target, ast.Name
            ):
                names.add(statement.target.id)
        bound[dotted_of(path)] = names
    return bound


def renamable_paths(files: list[str]) -> list[str]:
    """Package folders and modules the convention covers: everything under a folder of Python."""
    paths = set()
    for path in files:
        if not path.endswith(".py") or path.startswith(NOT_IN_MAP):
            continue
        paths.add(path)
        folder = parent_of(path)
        while folder:
            paths.add(folder)
            folder = parent_of(folder)
    return sorted(paths)


# ---------------------------------------------------------------------------- the map


@dataclass
class RenameMap:
    """The reviewed renames: `pending` maps a current path to its new name, `done` an old path
    to its new path."""

    pending: dict[str, str]
    done: dict[str, str]

    @staticmethod
    def load() -> "RenameMap":
        if not MAP_FILE.exists():
            sys.exit(f"No map yet: run `{Path(__file__).name} make-map` first.")
        data = json.loads(MAP_FILE.read_text(encoding="utf-8"))
        return RenameMap(pending=data["pending"], done=data["done"])

    def save(self) -> None:
        data = {"pending": dict(sorted(self.pending.items())), "done": self.done}
        MAP_FILE.write_text(
            json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n"
        )


def map_problems(pending: dict[str, str], files: list[str]) -> list[str]:
    """What is wrong with the pending renames against the tree as it is now."""
    problems = []
    existing = set(renamable_paths(files))
    for path, new_name in pending.items():
        if path not in existing:
            problems.append(f"{path}: not in the tree (moved, or a typo)")
        if not is_pep8(new_name) or new_name.endswith(".py") != path.endswith(".py"):
            problems.append(
                f"{path}: {new_name!r} is not a PEP 8 name of the same kind"
            )

    children: dict[str, list[str]] = defaultdict(list)
    for path in existing:
        children[parent_of(path)].append(last_name(path))
    for folder, names in children.items():
        seen: dict[str, str] = {}
        for name in names:
            path = f"{folder}/{name}" if folder else name
            new = pending.get(path, name)
            key = stem(
                new
            ).lower()  # Windows can't hold dice.py beside Dice.py, nor x/ beside x.py
            if key in seen:
                problems.append(f"{path} and {seen[key]} would both be {stem(new)!r}")
            seen[key] = path

    for path, new_name in pending.items():
        if "/" in path:
            continue
        name = stem(new_name)
        found = (
            importlib.util.find_spec(name)
            if name not in sys.builtin_module_names
            else None
        )
        if name in sys.stdlib_module_names or name in sys.builtin_module_names or found:
            problems.append(
                f"{path}: {name!r} would shadow an installed or standard module"
            )
    return problems


def one_letter_words(name: str) -> bool:
    """A word of one letter in a generated name usually means a split acronym (`dn_d2024`)."""
    return any(len(word) == 1 and word.isalpha() for word in stem(name).split("_"))


def make_map(update: bool) -> None:
    files = repo_files()
    old = RenameMap.load() if update else RenameMap(pending={}, done={})
    if MAP_FILE.exists() and not update:
        sys.exit(
            f"{MAP_FILE.name} exists: pass --update to add new paths and keep the reviewed ones."
        )
    pending = {}
    for path in renamable_paths(files):
        name = last_name(path)
        if is_pep8(name):
            continue
        suffix = ".py" if name.endswith(".py") else ""
        pending[path] = old.pending.get(path, snake_case(stem(name)) + suffix)

    added = sorted(set(pending) - set(old.pending))
    dropped = sorted(set(old.pending) - set(pending))
    RenameMap(pending=pending, done=old.done).save()
    print(
        f"{MAP_FILE.name}: {len(pending)} pending, {len(added)} added, {len(dropped)} dropped."
    )
    for path in dropped:
        print(f"  dropped (no longer in the tree): {path}")
    review = [path for path in added if one_letter_words(pending[path])]
    if review:
        print("Check these by hand (a one-letter word is often a split acronym):")
        for path in review:
            print(f"  {path} -> {pending[path]}")
    for problem in map_problems(pending, files):
        print(f"  PROBLEM {problem}")


# ---------------------------------------------------------------------------- a selection


class Selection:
    """The renames one `apply` run makes, and every name they change, old to new."""

    def __init__(self, renames: dict[str, str], files: list[str]):
        self.renames = renames
        self.files = files
        self.dotted: dict[str, str] = {}
        self.import_names = python_paths(files)
        self.init_bindings = names_bound_by_inits(files)
        for name, path in self.import_names.items():
            new = dotted_of(self.new_path(path))
            if new != name:
                self.dotted[name] = new
        self.tree = PathTree(files, self.new_path)
        self.roots = {path.split("/")[0] for path in renames}
        self.root_names = {stem(root) for root in self.roots}

    def new_path(self, path: str) -> str:
        parts = path.split("/")
        new_parts = []
        for index, part in enumerate(parts):
            new_parts.append(self.renames.get("/".join(parts[: index + 1]), part))
        return "/".join(new_parts)

    def new_dotted(self, name: str) -> str | None:
        """The new import name of a module or package, or None when it doesn't change."""
        return self.dotted.get(name)

    def is_module(self, name: str) -> bool:
        """Does `name` import a module or package, rather than something its package's
        __init__.py binds under the same name?"""
        if name not in self.import_names:
            return False
        package, _, last = name.rpartition(".")
        return last not in self.init_bindings.get(package, set())

    def may_mention(self, text: str) -> bool:
        """Cheap test before parsing: could this text name anything the selection renames?"""
        return any(root in text for root in self.root_names)


def select(
    pending: dict[str, str], trees: list[str], shallows: list[str]
) -> dict[str, str]:
    chosen = {}
    for selector, deep in [(path, True) for path in trees] + [
        (path, False) for path in shallows
    ]:
        root = "" if selector in (".", "./") else selector.strip("/")
        matched = {}
        for path, new_name in pending.items():
            inside = path.startswith(root + "/") if root else True
            if path == root or (deep and inside):
                matched[path] = new_name
            elif not deep and parent_of(path) == root and path.endswith(".py"):
                matched[path] = new_name
        if not matched:
            sys.exit(f"Nothing pending under {selector!r}.")
        chosen.update(matched)
    return chosen


# ---------------------------------------------------------------------------- text


@dataclass
class PathNode:
    """One folder or file of the tree: its name after the selection's renames, and its children."""

    new_name: str
    children: dict[str, "PathNode"] = field(default_factory=dict)


class PathTree:
    """Every path in the repo, to recognise paths in text and give their new spelling."""

    def __init__(self, files: list[str], new_path: Callable[[str], str]):
        self.root = PathNode(new_name="")
        for path in files:
            node = self.root
            parts = path.split("/")
            for index, part in enumerate(parts):
                if part not in node.children:
                    new_part = last_name(new_path("/".join(parts[: index + 1])))
                    node.children[part] = PathNode(new_name=new_part)
                node = node.children[part]


@dataclass(frozen=True)
class PathMatch:
    """A run of a split path (`parts[start:end]`) that names repo paths, spelled anew."""

    end: int
    parts: list[str]


class TextRewriter:
    """Rewrites the module paths a selection renames wherever text names them."""

    def __init__(self, selection: Selection):
        self.selection = selection

    def rewrite(self, text: str) -> str:
        if not self.selection.may_mention(text):
            return text
        text = IMPORT_TEXT.sub(self._import_line, text)
        return PATH_TEXT.sub(self._path, text)

    def _import_line(self, match: re.Match[str]) -> str:
        if match.group("plain"):
            module = match.group("plain")
            return f"import {self.selection.new_dotted(module) or module}"
        module = match.group("module")
        names = []
        for name in re.split(r", *", match.group("names")):
            new = self.selection.new_dotted(f"{module}.{name}")
            is_module = self.selection.is_module(f"{module}.{name}")
            names.append(new.rpartition(".")[2] if new and is_module else name)
        separator = ", " if ", " in match.group("names") else ","
        return f"from {self.selection.new_dotted(module) or module} import {separator.join(names)}"

    def _path(self, match: re.Match[str]) -> str:
        text = match.group()
        parts = SEPARATOR.split(text)
        for start in self._path_starts(match, parts):
            found = self._walk(parts, start)
            if found is not None:
                return "".join(parts[:start] + found.parts + parts[found.end :])
        return text

    @staticmethod
    def _path_starts(match: re.Match[str], parts: list[str]) -> list[int]:
        """Where a repo path may begin in a run of words: at its start, unless the run goes on
        another path (`blob/<commit>/Core/Dice.py`, a link pinned to an old commit, or
        `self.Core`); after a relative `../`; and after the repo's own folder name
        (`...\\DungeonsAndDragonsBuilds\\Core\\Dice.py`)."""
        starts = []
        before = match.string[: match.start()]
        after_root = before.endswith(
            ("}/", "}\\")
        )  # ${workspaceFolder}/RunCombatSimulator.py
        if (
            not before.endswith(("/", "\\"))
            or after_root
            or RELATIVE_PREFIX.search(before)
        ):
            starts.append(0)
        for index in range(0, len(parts) - 2, 2):
            if parts[index] == REPO.name and parts[index + 1] in ("/", "\\"):
                starts.append(index + 2)
        return starts

    def _walk(self, parts: list[str], start: int) -> PathMatch | None:
        """The longest run from `start` that names repo paths, if it is clearly a path."""
        node: PathNode | None = self.selection.tree.root
        out: list[str] = []
        index = start
        segments = 0
        ends_in_file = False
        while node is not None and index < len(parts) and parts[index]:
            segment = parts[index]
            after = parts[index + 1] if index + 1 < len(parts) else ""
            following = parts[index + 2] if index + 2 < len(parts) else ""
            if after == "." and f"{segment}.{following}" in node.children:
                child = node.children[f"{segment}.{following}"]
                new_stem, _, new_suffix = child.new_name.rpartition(".")
                out.extend([new_stem, ".", new_suffix])
                index += 3
                ends_in_file = True
                node = None
            elif segment in node.children:
                node = node.children[segment]
                out.append(node.new_name)
                index += 1
            elif f"{segment}.py" in node.children and after != "/":
                out.append(stem(node.children[f"{segment}.py"].new_name))
                index += 1
                node = None
            elif GLOB_SEGMENT.fullmatch(segment):
                new_segment = self._glob(node, segment)
                if new_segment is None:
                    break
                out.append(new_segment)
                index += 1
                node = None
            else:
                break
            segments += 1
            if index < len(parts) and parts[index] and node is not None:
                out.append(parts[index])  # the separator to the next segment
                index += 1
        if out and out[-1] in (".", "/", "\\"):
            out.pop()
            index -= 1
        # `Core/` is a folder, but `Core\s` is a regex: a backslash path needs two names.
        trailing_slash = index < len(parts) and parts[index] == "/"
        clearly_a_path = (
            segments >= 2 or ends_in_file or (segments == 1 and trailing_slash)
        )
        if not clearly_a_path or out == parts[start:index]:
            return None
        return PathMatch(end=index, parts=out)

    @staticmethod
    def _glob(node: PathNode, segment: str) -> str | None:
        """`CR_*` -> `cr_*` when every folder it matches is renamed to match the new glob."""
        pattern = PLACEHOLDER.sub("*", segment)
        matched = [
            child
            for name, child in node.children.items()
            if fnmatch.fnmatchcase(name, pattern)
        ]
        literal = PLACEHOLDER.split(segment)[0].rstrip("*")
        new_segment = snake_case(literal) + segment[len(literal) :]
        new_pattern = PLACEHOLDER.sub("*", new_segment)
        if not matched or not all(
            fnmatch.fnmatchcase(child.new_name, new_pattern) for child in matched
        ):
            return None
        return new_segment


# ---------------------------------------------------------------------------- Python


@dataclass
class PythonEdits:
    """What to change in one parsed file, keyed by the original nodes."""

    expressions: dict[cst.CSTNode, cst.BaseExpression] = field(default_factory=dict)
    alias_names: dict[cst.ImportAlias, cst.BaseExpression] = field(default_factory=dict)
    from_modules: dict[cst.ImportFrom, cst.BaseExpression] = field(default_factory=dict)
    string_names: dict[cst.SimpleString, list[tuple[str, str]]] = field(
        default_factory=lambda: defaultdict(list)
    )
    conflicts: list[str] = field(default_factory=list)


def expression(dotted: str) -> cst.BaseExpression:
    return cst.parse_expression(dotted)


class ImportCollector(cst.CSTVisitor):
    def __init__(self) -> None:
        self.imports: list[cst.Import | cst.ImportFrom] = []

    def visit_Import(self, node: cst.Import) -> None:
        self.imports.append(node)

    def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
        self.imports.append(node)


class PythonAnalysis:
    """Finds every import of a renamed module in one file, and every use of what it binds."""

    def __init__(self, wrapper: MetadataWrapper, path: str, selection: Selection):
        self.selection = selection
        self.package = dotted_of(parent_of(path)) if parent_of(path) else ""
        self.parents = wrapper.resolve(ParentNodeProvider)
        self.scopes: set[Scope] = {
            scope for scope in wrapper.resolve(ScopeProvider).values() if scope
        }
        self.bindings: dict[cst.CSTNode, list[Assignment]] = defaultdict(list)
        for scope in self.scopes:
            for assignment in scope.assignments:
                if isinstance(assignment, Assignment):
                    self.bindings[assignment.node].append(assignment)
        self.edits = PythonEdits()
        collector = ImportCollector()
        wrapper.module.visit(collector)
        for node in collector.imports:
            if isinstance(node, cst.Import):
                self._import(node)
            else:
                self._import_from(node)

    def _import(self, node: cst.Import) -> None:
        for alias in node.names:
            name = get_full_name_for_node(alias.name) or ""
            new = self.selection.new_dotted(name)
            if new:
                self.edits.alias_names[alias] = expression(new)
        for assignment in self.bindings[node]:
            for access in assignment.references:
                if isinstance(access.node, (cst.Name, cst.Attribute)):
                    self._module_chain(access.node)

    def _module_chain(self, node: cst.Name | cst.Attribute) -> None:
        """`Combat.Monsters.catalog.x` after `import Combat.Monsters`: rewrite the longest
        chain that is a module."""
        longest: cst.CSTNode | None = None
        current: cst.CSTNode = node
        while True:
            name = get_full_name_for_node(current)
            if name and self.selection.is_module(name):
                longest = current
            parent = self.parents.get(current)
            if not (isinstance(parent, cst.Attribute) and parent.value is current):
                break
            current = parent
        if longest is not None:
            new = self.selection.new_dotted(get_full_name_for_node(longest) or "")
            if new:
                self.edits.expressions[longest] = expression(new)

    def _absolute(self, node: cst.ImportFrom) -> str | None:
        module = get_full_name_for_node(node.module) if node.module else ""
        level = len(node.relative)
        if not level:
            return module
        package = self.package.split(".") if self.package else []
        if level - 1 > len(package):
            return None
        base = package[: len(package) - (level - 1)]
        return ".".join(base + ([module] if module else []))

    def _import_from(self, node: cst.ImportFrom) -> None:
        absolute = self._absolute(node)
        if absolute is None:
            return
        new_absolute = self.selection.new_dotted(absolute)
        if new_absolute and node.module is not None:
            module = get_full_name_for_node(node.module) or ""
            kept = len(module.split("."))
            new_module = (
                ".".join(new_absolute.split(".")[-kept:])
                if node.relative
                else new_absolute
            )
            self.edits.from_modules[node] = expression(new_module)
        if isinstance(node.names, cst.ImportStar):
            return
        for alias in node.names:
            name = get_full_name_for_node(alias.name) or ""
            full = f"{absolute}.{name}" if absolute else name
            new_full = self.selection.new_dotted(full)
            if not new_full or not self.selection.is_module(full):
                continue
            new_name = new_full.rpartition(".")[2]
            if new_name == name:
                continue
            self.edits.alias_names[alias] = cst.Name(new_name)
            if alias.asname is None:
                self._rename_binding(node, name, new_name)

    def _rename_binding(self, node: cst.ImportFrom, name: str, new_name: str) -> None:
        for scope in self.scopes:
            if scope.assignments[new_name] or scope.accesses[new_name]:
                self.edits.conflicts.append(
                    f"`{name}` becomes `{new_name}`, a name this file already uses"
                )
                return
        for assignment in self.bindings[node]:
            if assignment.name != name:
                continue
            for access in assignment.references:
                if isinstance(access.node, cst.Name):
                    self.edits.expressions[access.node] = cst.Name(new_name)
                elif isinstance(access.node, cst.SimpleString):
                    self.edits.string_names[access.node].append((name, new_name))


class PythonRewriter(cst.CSTTransformer):
    """Applies one file's edits, and rewrites paths in its strings and comments."""

    def __init__(self, edits: PythonEdits, text: TextRewriter):
        self.edits = edits
        self.text = text

    def leave_Name(
        self, original_node: cst.Name, updated_node: cst.Name
    ) -> cst.BaseExpression:
        return self.edits.expressions.get(original_node, updated_node)

    def leave_Attribute(
        self, original_node: cst.Attribute, updated_node: cst.Attribute
    ) -> cst.BaseExpression:
        return self.edits.expressions.get(original_node, updated_node)

    def leave_ImportAlias(
        self, original_node: cst.ImportAlias, updated_node: cst.ImportAlias
    ) -> cst.ImportAlias:
        new = self.edits.alias_names.get(original_node)
        if new is None:
            return updated_node
        assert isinstance(new, (cst.Name, cst.Attribute))
        return updated_node.with_changes(name=new)

    def leave_ImportFrom(
        self, original_node: cst.ImportFrom, updated_node: cst.ImportFrom
    ) -> cst.ImportFrom:
        new = self.edits.from_modules.get(original_node)
        return updated_node if new is None else updated_node.with_changes(module=new)

    def leave_SimpleString(
        self, original_node: cst.SimpleString, updated_node: cst.SimpleString
    ) -> cst.SimpleString:
        value = updated_node.value
        for name, new_name in self.edits.string_names.get(original_node, []):
            value = re.sub(rf"(?<![\w.]){re.escape(name)}(?!\w)", new_name, value)
        value = self.text.rewrite(value)
        return (
            updated_node
            if value == updated_node.value
            else updated_node.with_changes(value=value)
        )

    def leave_FormattedStringText(
        self,
        original_node: cst.FormattedStringText,
        updated_node: cst.FormattedStringText,
    ) -> cst.FormattedStringText:
        value = self.text.rewrite(updated_node.value)
        return (
            updated_node
            if value == updated_node.value
            else updated_node.with_changes(value=value)
        )

    def leave_Comment(
        self, original_node: cst.Comment, updated_node: cst.Comment
    ) -> cst.Comment:
        value = self.text.rewrite(updated_node.value)
        return (
            updated_node
            if value == updated_node.value
            else updated_node.with_changes(value=value)
        )


@dataclass(frozen=True)
class FileChange:
    """A file's new text, and anything that stops the run."""

    path: str
    old_text: str
    new_text: str
    conflicts: tuple[str, ...] = ()


def rewrite_python(
    path: str, source: str, selection: Selection, text: TextRewriter
) -> FileChange:
    if not (selection.may_mention(source) or "from ." in source):
        return FileChange(path, source, source)
    try:
        wrapper = MetadataWrapper(cst.parse_module(source))
    except cst.ParserSyntaxError as error:
        return FileChange(path, source, source, (f"can't parse: {error.message}",))
    analysis = PythonAnalysis(wrapper, path, selection)
    new_source = wrapper.module.visit(PythonRewriter(analysis.edits, text)).code
    return FileChange(path, source, new_source, tuple(analysis.edits.conflicts))


def read_text(path: str) -> str | None:
    """The file's text with its line endings kept, or None for a binary file."""
    data = (REPO / path).read_bytes()
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def is_text_file(path: str) -> bool:
    suffix = Path(path).suffix
    return suffix in TEXT_SUFFIXES or suffix == ""


_worker_selection: Selection | None = None


def _start_worker(renames: dict[str, str], files: list[str]) -> None:
    global _worker_selection
    _worker_selection = Selection(renames, files)


def change_for(path: str) -> FileChange | None:
    """One file's change, in a worker process: parsing every file one by one takes minutes."""
    assert _worker_selection is not None
    source = read_text(path)
    if source is None:
        return None
    text = TextRewriter(_worker_selection)
    if path.endswith(".py"):
        change = rewrite_python(path, source, _worker_selection, text)
    else:
        change = FileChange(path, source, text.rewrite(source))
    return change if change.new_text != source or change.conflicts else None


def changes_for(selection: Selection) -> list[FileChange]:
    paths = [
        path
        for path in selection.files
        if path not in NOT_REWRITTEN
        and path not in LOCKED_LOGS
        and (path.endswith(".py") or is_text_file(path))
    ]
    with ProcessPoolExecutor(
        initializer=_start_worker, initargs=(selection.renames, selection.files)
    ) as pool:
        results = pool.map(change_for, paths, chunksize=16)
        return [change for change in results if change is not None]


# ---------------------------------------------------------------------------- apply


def git(*args: str) -> None:
    subprocess.run(["git", *args], cwd=REPO, check=True, capture_output=True)


def move(path: str, new_name: str) -> None:
    """`git mv`, through a temporary name when only the case changes (Windows ignores those)."""
    new_path = f"{parent_of(path)}/{new_name}" if parent_of(path) else new_name
    if path.lower() == new_path.lower():
        temporary = f"{path}.renaming"
        git("mv", "--", path, temporary)
        git("mv", "--", temporary, new_path)
    else:
        git("mv", "--", path, new_path)


def issues_module() -> ModuleType:
    """The discovered-issues script, for the lock every writer of the shared logs takes."""
    script = Path(__file__).resolve().parents[1] / "discovered-issues" / "issues.py"
    spec = importlib.util.spec_from_file_location("issues", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rewrite_locked_logs(selection: Selection, dry_run: bool) -> list[str]:
    issues = issues_module()
    text = TextRewriter(selection)
    changed = []
    for name in sorted(LOCKED_LOGS):
        path = REPO / name
        if not path.exists():
            continue
        with issues.Lock(path):
            old = path.read_text(encoding="utf-8")
            new = text.rewrite(old)
            if new != old:
                changed.append(name)
                if not dry_run:
                    issues.write_atomically(path, new)
    return changed


def remove_caches() -> int:
    removed = 0
    for cache in REPO.rglob("__pycache__"):
        relative = cache.relative_to(REPO).as_posix() + "/"
        if relative.startswith(SKIPPED_PREFIXES):
            continue
        shutil.rmtree(cache, ignore_errors=True)
        removed += 1
    return removed


class DirtyFiles(StrEnum):
    """What `apply` does with a file it would touch that has uncommitted changes."""

    STOP = "stop"
    TOUCH = "touch"
    # Leave the file's text alone. A file that moves can't be left behind,
    # so that one still stops the run.
    SKIP = "skip"


def apply(
    selected: dict[str, str], dry_run: bool, show_diff: bool, dirty_files_do: DirtyFiles
) -> None:
    rename_map = RenameMap.load()
    files = repo_files()
    problems = map_problems(selected, files)
    if problems:
        sys.exit("The map has problems:\n  " + "\n  ".join(problems))
    selection = Selection(selected, files)
    changes = changes_for(selection)
    moved_files = [path for path in files if selection.new_path(path) != path]

    dirty = dirty_files() & ({change.path for change in changes} | set(moved_files))
    if dirty_files_do is DirtyFiles.SKIP:
        skipped = sorted(dirty - set(moved_files))
        changes = [change for change in changes if change.path not in skipped]
        dirty &= set(moved_files)
        if skipped:
            print("Left alone, with uncommitted changes (update them by hand later):")
            for path in skipped:
                print(f"  {path}")
    stop_for_dirty = bool(dirty) and dirty_files_do is not DirtyFiles.TOUCH

    conflicts = [
        f"{change.path}: {reason}" for change in changes for reason in change.conflicts
    ]
    print(f"{len(selected)} renames: {len(moved_files)} files move.")
    print(
        f"{len(changes)} files change ("
        + f"{sum(c.path.endswith('.py') for c in changes)} Python)."
    )
    for change in changes:
        if show_diff:
            sys.stdout.writelines(
                difflib.unified_diff(
                    change.old_text.splitlines(keepends=True),
                    change.new_text.splitlines(keepends=True),
                    fromfile=change.path,
                    tofile=selection.new_path(change.path),
                )
            )
    if conflicts:
        print(
            "Conflicts (fix these first, e.g. import the class instead of the module):"
        )
        for conflict in conflicts:
            print(f"  {conflict}")
    if stop_for_dirty:
        print(
            "Uncommitted changes in files this run touches"
            + " (commit them, or --allow-dirty / --skip-dirty):"
        )
        for path in sorted(dirty):
            print(f"  {path}")
    logs = rewrite_locked_logs(selection, dry_run=True)
    if logs:
        print(f"Shared logs to rewrite under their lock: {', '.join(logs)}")
    if dry_run or conflicts or stop_for_dirty:
        print("Dry run: nothing changed." if dry_run else "Stopped: nothing changed.")
        return

    remove_caches()
    for path in sorted(selected, key=lambda p: p.count("/"), reverse=True):
        move(path, selected[path])
    for change in changes:
        target = REPO / selection.new_path(change.path)
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(change.new_text)
    rewrite_locked_logs(selection, dry_run=False)

    for path in selected:
        del rename_map.pending[path]
        rename_map.done[path] = selection.new_path(path)
    rename_map.pending = {
        selection.new_path(path): name for path, name in rename_map.pending.items()
    }
    rename_map.save()
    print(f"Moved {len(selected)} paths and rewrote {len(changes) + len(logs)} files.")
    report({path: selection.new_path(path) for path in selected})


# ---------------------------------------------------------------------------- report


@dataclass(frozen=True)
class OldName:
    """A renamed path's old spellings, to search for after the rename."""

    path: str
    dotted: str
    name: str


def old_names(done: dict[str, str]) -> list[OldName]:
    names = []
    for old_path, new_path in done.items():
        if last_name(old_path) != last_name(new_path):
            names.append(
                OldName(old_path, dotted_of(old_path), stem(last_name(old_path)))
            )
    return names


def report_patterns(
    names: list[OldName], files_now: list[str]
) -> dict[str, re.Pattern[str]]:
    """What a leftover old name looks like, by kind: a path, a file name no file has any more,
    a string holding an old folder name (`"Core"`), a loader naming an old name."""
    names_now = {last_name(path) for path in files_now}
    paths = []
    files = []
    folders = []
    words = []
    for name in names:
        is_module = name.path.endswith(".py")
        windows_path = name.path.replace("/", "\\")
        tail = "" if is_module else r"[/\\]"
        paths.append(f"{re.escape(name.path)}{tail}")
        paths.append(f"{re.escape(windows_path)}{tail}")
        follows = r"\b" if is_module else r"(?=\.[A-Za-z_])"
        paths.append(f"{re.escape(name.dotted)}{follows}")
        if is_module and f"{name.name}.py" not in names_now:
            files.append(re.escape(f"{name.name}.py"))
        if not is_module:
            folders.append(re.escape(name.name))
        words.append(re.escape(name.name))

    def any_of(options: list[str]) -> str:
        return "|".join(sorted(set(options), key=len, reverse=True)) or "(?!)"

    return {
        "old path": re.compile(rf"(?<![\w.-])(?:{any_of(paths)})(?![\w-])"),
        "old file name": re.compile(rf"(?<![\w.-])(?:{any_of(files)})\b"),
        "string naming an old folder": re.compile(
            rf"""(?<![\w.])["'](?:{any_of(folders)})["']"""
        ),
        "loads by name": re.compile(rf"\b(?:{any_of(words)})\b"),
    }


def report(done: dict[str, str]) -> None:
    """Every old spelling still found, and every loader that names a renamed module by text."""
    names = old_names(done)
    if not names:
        print("Report: no renamed names to look for.")
        return
    files = repo_files()
    patterns = report_patterns(names, files)
    found: dict[str, list[str]] = defaultdict(list)
    for path in files:
        if path in NOT_REWRITTEN or not (path.endswith(".py") or is_text_file(path)):
            continue
        text = read_text(path)
        if text is None:
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            where = f"{path}:{number}: {line.strip()[:140]}"
            for kind in ("old path", "old file name"):
                if patterns[kind].search(line):
                    found[kind].append(where)
                    break
            if not path.endswith(".py"):
                continue
            if patterns["string naming an old folder"].search(line):
                found["string naming an old folder"].append(where)
            if LOADS_BY_NAME.search(line) and patterns["loads by name"].search(line):
                found["loads by name"].append(where)
    if not found:
        print("Report: no old names left.")
        return
    print("Report: check each of these by hand.")
    for kind, lines in found.items():
        print(f"\n{kind} ({len(lines)}):")
        for line in lines:
            print(f"  {line}")


# ---------------------------------------------------------------------------- CLI


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)

    make = commands.add_parser(
        "make-map", help="write the map from the tree (PascalCase -> snake_case)"
    )
    make.add_argument(
        "--update", action="store_true", help="add new paths, keep the reviewed ones"
    )

    commands.add_parser("check", help="check the pending renames against the tree")

    run = commands.add_parser(
        "apply", help="rename the selected entries and every reference"
    )
    run.add_argument(
        "--tree", action="append", default=[], help="P and everything below it"
    )
    run.add_argument(
        "--shallow",
        action="append",
        default=[],
        help="P and the modules directly in it",
    )
    run.add_argument(
        "--dry-run", action="store_true", help="print what would change, change nothing"
    )
    run.add_argument(
        "--diff", action="store_true", help="print a unified diff of every changed file"
    )
    dirty = run.add_mutually_exclusive_group()
    dirty.add_argument(
        "--allow-dirty",
        dest="dirty_files_do",
        action="store_const",
        const=DirtyFiles.TOUCH,
        help="rewrite files with uncommitted changes too",
    )
    dirty.add_argument(
        "--skip-dirty",
        dest="dirty_files_do",
        action="store_const",
        const=DirtyFiles.SKIP,
        help="leave files with uncommitted changes alone and list them",
    )
    run.set_defaults(dirty_files_do=DirtyFiles.STOP)

    look = commands.add_parser(
        "report", help="list old names still found, for renames already done"
    )
    look.add_argument(
        "--tree", action="append", default=[], help="only renames under this old path"
    )

    args = parser.parse_args()
    if args.command == "make-map":
        make_map(args.update)
    elif args.command == "check":
        problems = map_problems(RenameMap.load().pending, repo_files())
        print("\n".join(problems) or "The map holds.")
        sys.exit(1 if problems else 0)
    elif args.command == "apply":
        if not args.tree and not args.shallow:
            parser.error("apply needs --tree or --shallow")
        selected = select(RenameMap.load().pending, args.tree, args.shallow)
        apply(selected, args.dry_run, args.diff, args.dirty_files_do)
    else:
        done = RenameMap.load().done
        if args.tree:
            done = {
                old: new
                for old, new in done.items()
                if any(old == root or old.startswith(root + "/") for root in args.tree)
            }
        report(done)


if __name__ == "__main__":
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(
            encoding="utf-8"
        )  # diffs hold any character; Windows' default can't
    os.chdir(REPO)
    main()
