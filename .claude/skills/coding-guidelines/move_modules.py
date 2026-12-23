"""Move, merge and split Python modules, and rewrite every reference to them.

rename_modules.py renames a module where it is; this script moves modules and folders
anywhere, merges several modules into one, and moves single top-level names (classes,
functions, constants) to another module. It works from a reviewed map beside it,
folder_structure_map.json, in named steps (Notes/done/folder-structure-plan.md):

    {"steps": {"3a": {"moves": {"core": "rules", "core/wording.py": "utils/wording.py"},
                      "names": {"core/definitions.py": {"Ability": "rules/abilities.py"}}}},
     "done": ["2"]}

- "moves" maps a file or folder (as it is now) to where it goes. A folder moves with
  everything in it, also files git doesn't track (logs), which are first copied to a backup
  folder outside the repo. A longer entry wins over its folder's. Several modules moved to
  one path are merged into it, in the map's order.
- "names" moves top-level names of a module to another module (new or not), with the
  imports their code needs. A module left with no code is removed.

`apply --step S` then, in one run:

1. works out every file's new path and text: moved names cut from their module and appended
   to their new one, merged modules joined (their imports deduplicated, `module.name` uses
   of a module merged into the same file made `name`), and every import and use rewritten,
   absolute and relative: `from old.module import Name` follows Name to its new home,
   `module.Name` uses of a module whose names moved import the name instead;
2. rewrites module paths in strings, comments, Markdown, JSON and config;
3. stops on a conflict (a name defined in two merged modules, a rewrite that would shadow a
   name), and on any import cycle the new tree has that today's doesn't;
4. moves the files (`git mv`, so history follows), writes the new texts and reports what it
   can't rewrite: old paths still in text, and code that finds modules by name.

    python .claude/skills/coding-guidelines/move_modules.py apply --step 3a --dry-run [--diff]
    python .claude/skills/coding-guidelines/move_modules.py apply --step 3a
    python .claude/skills/coding-guidelines/move_modules.py check

`--root` runs it on another checkout (the tests use a temporary one). Files with
uncommitted changes stop the run, as in rename_modules.py (`--allow-dirty`).
"""

import argparse
import ast
import difflib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterable

import libcst as cst
from libcst.helpers import get_full_name_for_node
from libcst.metadata import (
    Assignment,
    MetadataWrapper,
    ParentNodeProvider,
    ScopeProvider,
)

from rename_modules import (
    LOADS_BY_NAME,
    LOCKED_LOGS,
    SKIPPED_PREFIXES,
    dotted_of,
    issues_module,
    is_text_file,
    last_name,
    parent_of,
    stem,
)

MAP_FILE = Path(__file__).with_name("folder_structure_map.json")
# Read but never rewritten: they name the old paths on purpose.
NOT_REWRITTEN = {
    ".claude/skills/coding-guidelines/move_modules.py",
    ".claude/skills/coding-guidelines/folder_structure_map.json",
    ".claude/skills/coding-guidelines/rename_modules.py",
    ".claude/skills/coding-guidelines/rename_map.json",
    "Notes/done/folder-structure-plan.md",
    "Notes/done/naming-convention-plan.md",
    "tests/tooling/test_move_modules.py",
}


class MoveError(Exception):
    """A map or a step that can't be applied as it stands."""


# ---------------------------------------------------------------------------- the repo


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True
    ).stdout.decode("utf-8")


def tracked_files(root: Path) -> list[str]:
    """Every tracked or untracked, not ignored file that exists, outside the skipped places."""
    listed = _git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return sorted(
        path
        for path in set(listed.split("\0"))
        if path
        and not path.startswith(SKIPPED_PREFIXES)
        and "__pycache__/" not in path
        and (root / path).is_file()
    )


def files_under(root: Path, folder: str) -> list[str]:
    """Every file in a folder, also those git ignores (logs), but no caches."""
    found = []
    for dirpath, dirnames, filenames in os.walk(root / folder):
        dirnames[:] = [name for name in dirnames if name != "__pycache__"]
        for name in filenames:
            found.append((Path(dirpath) / name).relative_to(root).as_posix())
    return sorted(found)


def dirty_files(root: Path) -> set[str]:
    status = _git(root, "status", "--porcelain", "-z", "--untracked-files=all")
    dirty = set()
    entries = iter(status.split("\0"))
    for entry in entries:
        if entry:
            dirty.add(entry[3:])
            if entry[0] == "R":
                dirty.add(next(entries, ""))
    return dirty


def read_text(root: Path, path: str) -> str | None:
    data = (root / path).read_bytes()
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


# ---------------------------------------------------------------------------- the map


@dataclass(frozen=True)
class StepMap:
    """One step of the map: paths to move and names to move."""

    moves: dict[str, str]
    names: dict[str, dict[str, str]]


def load_step(map_file: Path, step: str) -> StepMap:
    data = json.loads(map_file.read_text(encoding="utf-8"))
    if step not in data["steps"]:
        raise MoveError(f"No step {step!r} in {map_file.name}.")
    if step in data.get("done", []):
        raise MoveError(f"Step {step!r} is done already.")
    entry = data["steps"][step]
    return StepMap(moves=entry.get("moves", {}), names=entry.get("names", {}))


def mark_done(map_file: Path, step: str) -> None:
    data = json.loads(map_file.read_text(encoding="utf-8"))
    data.setdefault("done", []).append(step)
    map_file.write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


# ---------------------------------------------------------------------------- the plan


def _module_of(path: str) -> str:
    return dotted_of(path)


@dataclass
class Plan:
    """Where every file goes, and every module and name, old to new.

    `module_new` maps an old module's (or package's) import name to its new one; a package
    whose folder moves whole maps by prefix (`package_new`). `name_home` maps an old module
    and one of its names to the module it now lives in. `self_merged` lists, for each merged
    module, the old modules that are now part of it."""

    root: Path
    files: list[str]
    file_new: dict[str, str] = field(default_factory=dict)
    module_new: dict[str, str] = field(default_factory=dict)
    package_new: dict[str, str] = field(default_factory=dict)
    name_home: dict[tuple[str, str], str] = field(default_factory=dict)
    merged: dict[str, list[str]] = field(default_factory=dict)
    removed: set[str] = field(default_factory=set)
    created: set[str] = field(default_factory=set)
    folder_new: dict[str, str] = field(default_factory=dict)
    old_modules: set[str] = field(default_factory=set)

    def new_path(self, path: str) -> str:
        return self.file_new.get(path, path)

    def key_of(self, target: str) -> str:
        """A moved name's target as the texts are keyed: the module that moves to `target`,
        when one does (the map names a target by its new path), else `target` itself."""
        if target in self.file_new:
            return target
        for old, new in self.file_new.items():
            if new == target:
                return old
        return target

    def new_module(self, dotted: str) -> str:
        """A module's or package's new import name (unchanged when it doesn't move)."""
        if dotted in self.module_new:
            return self.module_new[dotted]
        parts = dotted.split(".")
        for end in range(len(parts) - 1, 0, -1):
            prefix = ".".join(parts[:end])
            if prefix in self.package_new:
                return ".".join([self.package_new[prefix], *parts[end:]])
        return dotted

    def new_homes(self) -> set[str]:
        """The import names of every module this step moves something into."""
        return set(self.name_home.values()) | {
            _module_of(new)
            for old, new in self.file_new.items()
            if new != old and new.endswith(".py")
        }

    def is_module(self, dotted: str) -> bool:
        return dotted in self.old_modules

    def home_of(self, module: str, name: str) -> str:
        """The new module `name`, imported from old `module`, lives in."""
        return self.name_home.get((module, name)) or self.new_module(module)


def build_plan(root: Path, step: StepMap, files: list[str]) -> Plan:
    plan = Plan(root=root, files=files)
    for path in files:
        if path.endswith(".py"):
            plan.old_modules.add(_module_of(path))
            folder = parent_of(path)
            while folder:
                plan.old_modules.add(dotted_of(folder))
                folder = parent_of(folder)

    # Files: the longest entry that holds the path wins.
    for old in sorted(step.moves, key=len):
        new = step.moves[old]
        if (root / old).is_dir():
            for path in files_under(root, old):
                plan.file_new[path] = new + path[len(old) :]
            plan.folder_new[old] = new
        elif (root / old).is_file():
            plan.file_new[old] = new
        else:
            raise MoveError(f"{old}: not in the tree (moved, or a typo)")
    targets: dict[str, list[str]] = defaultdict(list)
    for old in step.moves:  # the map's order for merges
        if (root / old).is_file():
            targets[step.moves[old]].append(old)
    for old, new in plan.file_new.items():
        if old not in targets[new]:
            targets[new].append(old)
    for new, olds in targets.items():
        if len(olds) > 1:
            if not all(old.endswith(".py") for old in olds) or not new.endswith(".py"):
                raise MoveError(f"{new}: only Python modules merge ({olds})")
            plan.merged[new] = olds
        if (root / new).exists() and new not in olds and new not in plan.file_new:
            raise MoveError(f"{new}: a file that stays is there already")

    for old, new in plan.file_new.items():
        if old.endswith(".py"):
            plan.module_new[_module_of(old)] = _module_of(new)
    for old, new in plan.folder_new.items():
        plan.package_new[dotted_of(old)] = dotted_of(new)
        plan.module_new[dotted_of(old)] = dotted_of(new)

    for source, names in step.names.items():
        if not (root / source).is_file():
            raise MoveError(f"{source}: not in the tree")
        tree = ast.parse((root / source).read_text(encoding="utf-8"))
        defined = _top_level_definitions(tree)
        for name, target in names.items():
            if name not in defined:
                raise MoveError(f"{source}: defines no top-level {name!r}")
            plan.name_home[(_module_of(source), name)] = _module_of(
                plan.new_path(target) if target in plan.file_new else target
            )
            if not (root / target).exists() and target not in plan.file_new.values():
                plan.created.add(target)
        if set(defined) <= set(names):
            plan.removed.add(source)
    return plan


def _top_level_definitions(tree: ast.Module) -> dict[str, ast.stmt]:
    """Each top-level class, function and assigned name, and the statement defining it."""
    defined: dict[str, ast.stmt] = {}
    for statement in tree.body:
        if isinstance(statement, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            defined[statement.name] = statement
        elif isinstance(statement, ast.Assign):
            for target in statement.targets:
                if isinstance(target, ast.Name):
                    defined[target.id] = statement
        elif isinstance(statement, ast.AnnAssign) and isinstance(
            statement.target, ast.Name
        ):
            defined[statement.target.id] = statement
    return defined


# ---------------------------------------------------------------------------- moving names


def _statement_spans(source: str, tree: ast.Module) -> list[tuple[int, int, ast.stmt]]:
    """Each top-level statement's line span (0-based, end exclusive), with the comment lines
    right above it and its decorators."""
    lines = source.splitlines(keepends=True)
    spans = []
    previous_end = 0
    for statement in tree.body:
        start = statement.lineno - 1
        decorators = getattr(statement, "decorator_list", [])
        if decorators:
            start = min(start, min(d.lineno for d in decorators) - 1)
        while start > previous_end and lines[start - 1].lstrip().startswith("#"):
            start -= 1
        end = statement.end_lineno or statement.lineno
        spans.append((start, end, statement))
        previous_end = end
    return spans


def _used_names(statement: ast.stmt) -> set[str]:
    return {node.id for node in ast.walk(statement) if isinstance(node, ast.Name)}


def _import_bindings(tree: ast.Module, package: str) -> dict[str, str]:
    """Each name a module's top-level imports bind, and the import line that binds it alone,
    absolute (the line goes to another module)."""
    bound: dict[str, str] = {}
    for statement in tree.body:
        if isinstance(statement, ast.Import):
            for alias in statement.names:
                name = alias.asname or alias.name.split(".")[0]
                text = f"import {alias.name}" + (
                    f" as {alias.asname}" if alias.asname else ""
                )
                bound[name] = text
        elif isinstance(statement, ast.ImportFrom) and statement.module != "__future__":
            module = statement.module or ""
            if statement.level:
                parts = package.split(".") if package else []
                parts = parts[: len(parts) - (statement.level - 1)]
                module = ".".join([*parts, module] if module else parts)
            for alias in statement.names:
                name = alias.asname or alias.name
                text = f"from {module} import {alias.name}" + (
                    f" as {alias.asname}" if alias.asname else ""
                )
                bound[name] = text
    return bound


def move_names(plan: Plan, step: StepMap, texts: dict[str, str]) -> None:
    """Cut every moved name's statement from its module and append it to its new module, with
    the import lines it needs. Imports are written with the old import names (the reference
    rewriting maps them later), except a name's new home, which is new already."""
    additions: dict[str, list[str]] = defaultdict(list)  # target path -> chunks
    imports_for: dict[str, list[str]] = defaultdict(list)
    project = {module.split(".")[0] for module in plan.old_modules} | {
        _module_of(target).split(".")[0]
        for names in step.names.values()
        for target in names.values()
    }
    for source, names in step.names.items():
        text = texts[source]
        tree = ast.parse(text)
        spans = _statement_spans(text, tree)
        lines = text.splitlines(keepends=True)
        bindings = _import_bindings(tree, _module_of(source).rpartition(".")[0])
        defined = _top_level_definitions(tree)
        source_module = _module_of(source)
        cut: set[int] = set()
        # Statements next to each other that go to the same module stay together, with
        # the lines between them (a run of constants).
        previous: tuple[str, int] | None = None  # (target, index in additions)
        for index, (start, end, statement) in enumerate(spans):
            moved = [
                name
                for name, definer in defined.items()
                if definer is statement and name in names
            ]
            if not moved:
                previous = None
                continue
            targets = {names[name] for name in moved}
            if len(targets) > 1 or len(moved) != sum(
                1 for definer in defined.values() if definer is statement
            ):
                raise MoveError(f"{source}: one statement defines {moved}, moved apart")
            target = targets.pop()
            key = plan.key_of(target)
            if previous is not None and previous[0] == key:
                previous_end = spans[index - 1][1]
                additions[key][-1] += (
                    "".join(lines[previous_end:end]).rstrip("\n") + "\n"
                )
                cut.update(range(previous_end, end))
            else:
                chunk = "".join(lines[start:end]).rstrip("\n") + "\n"
                additions[key].append(chunk)
                cut.update(range(start, end))
            previous = (key, len(additions[key]) - 1)
            for used in sorted(_used_names(statement) - set(moved)):
                if used in bindings:
                    imports_for[plan.key_of(target)].append(bindings[used])
                elif used in defined and defined[used] is not statement:
                    home = names.get(used)
                    if home is None:
                        imports_for[plan.key_of(target)].append(
                            f"from {source_module} import {used}"
                        )
                    elif home != target:
                        imports_for[plan.key_of(target)].append(
                            f"from {_module_of(plan.new_path(home) if home in plan.file_new else home)} import {used}"
                        )
        kept = [line for index, line in enumerate(lines) if index not in cut]
        new_text = re.sub(r"\n{3,}", "\n\n\n", "".join(kept)).rstrip("\n") + "\n"
        # What stays and still uses a moved name imports it from its new home.
        remaining = ast.parse(new_text)
        used_after = set()
        for statement in remaining.body:
            used_after |= _used_names(statement)
        needed = sorted(name for name in names if name in used_after)
        if source in plan.removed:
            new_text = ""
        elif needed:
            by_home: dict[str, list[str]] = defaultdict(list)
            for name in needed:
                target = names[name]
                by_home[
                    _module_of(
                        plan.new_path(target) if target in plan.file_new else target
                    )
                ].append(name)
            lines_added = "".join(
                f"from {home} import {', '.join(found)}\n"
                for home, found in sorted(by_home.items())
            )
            new_text = _insert_after_imports(new_text, lines_added)
        texts[source] = new_text
    for target, chunks in additions.items():
        existing = texts.get(target, "")
        ordered = _ordered_imports(imports_for[target], project)
        header = "".join(f"{line}\n" for line in ordered)
        body = "\n\n".join(chunks)
        if existing.strip():
            already = set(existing.splitlines())
            outside = [
                line
                for line in ordered
                if line and line not in already and _top_module(line) not in project
            ]
            inside = [
                line
                for line in ordered
                if line and line not in already and _top_module(line) in project
            ]
            with_imports = _insert_after_imports(
                existing, "".join(f"{line}\n" for line in inside)
            )
            with_imports = _insert_after_imports(
                with_imports,
                "".join(f"{line}\n" for line in outside),
                project=project,
            )
            texts[target] = with_imports.rstrip("\n") + "\n\n\n" + body
        else:
            texts[target] = header + ("\n\n" if header else "") + body


def _ordered_imports(lines: list[str], project: set[str]) -> list[str]:
    """Each import once: the standard library's and installed packages' first, then the
    project's, each sorted (as isort would)."""
    unique = list(dict.fromkeys(lines))
    outside = sorted(line for line in unique if _top_module(line) not in project)
    inside = sorted(line for line in unique if _top_module(line) in project)
    return outside + ([""] if outside and inside else []) + inside


def _top_module(import_line: str) -> str:
    return import_line.split()[1].lstrip(".").split(".")[0]


def _insert_after_imports(
    text: str, lines_added: str, project: set[str] | None = None
) -> str:
    """`lines_added` after the module's docstring and top-level imports; with `project`,
    after the last import of a module outside the project instead (standard library and
    installed packages come first), when there is one."""
    if not lines_added:
        return text
    tree = ast.parse(text)
    insert_at = 0
    last_outside: int | None = None
    for statement in tree.body:
        if isinstance(statement, ast.Import):
            top = statement.names[0].name.split(".")[0]
        elif isinstance(statement, ast.ImportFrom):
            top = "." if statement.level else (statement.module or "").split(".")[0]
        else:
            top = None
        if top is not None and project is not None and top not in project | {"."}:
            if top != "__future__":
                last_outside = statement.end_lineno or statement.lineno
        if isinstance(statement, (ast.Import, ast.ImportFrom)) or (
            isinstance(statement, ast.Expr)
            and isinstance(statement.value, ast.Constant)
            and isinstance(statement.value.value, str)
            and statement is tree.body[0]
        ):
            insert_at = statement.end_lineno or statement.lineno
        else:
            break
    if last_outside is not None:
        insert_at = last_outside
    lines = text.splitlines(keepends=True)
    return "".join(lines[:insert_at]) + lines_added + "".join(lines[insert_at:])


# ---------------------------------------------------------------------------- references


@dataclass
class Rewrites:
    """What to change in one parsed file."""

    statements: dict[cst.CSTNode, list[cst.BaseSmallStatement]] = field(
        default_factory=dict
    )
    expressions: dict[cst.CSTNode, cst.BaseExpression] = field(default_factory=dict)
    added_imports: dict[cst.CSTNode, list[cst.BaseSmallStatement]] = field(
        default_factory=lambda: defaultdict(list)
    )
    conflicts: list[str] = field(default_factory=list)


def _import_from(module: str, names: list[tuple[str, str | None]]) -> cst.ImportFrom:
    statement = cst.parse_statement(
        f"from {module} import "
        + ", ".join(
            name + (f" as {alias}" if alias and alias != name else "")
            for name, alias in names
        )
    )
    assert isinstance(statement, cst.SimpleStatementLine)
    small = statement.body[0]
    assert isinstance(small, cst.ImportFrom)
    return small


class ReferenceAnalysis:
    """Every import in one file that the plan changes, and every use of what it binds."""

    def __init__(
        self,
        wrapper: MetadataWrapper,
        plan: Plan,
        old_module: str,
        new_module: str,
        is_package: bool = False,
    ):
        self.plan = plan
        self.old_module = old_module
        self.new_module = new_module
        # A relative import counts from the package: a package's __init__.py is its own.
        self.package = old_module if is_package else old_module.rpartition(".")[0]
        self.new_package = new_module if is_package else new_module.rpartition(".")[0]
        self.rewrites = Rewrites()
        self.parents = wrapper.resolve(ParentNodeProvider)
        scopes = {scope for scope in wrapper.resolve(ScopeProvider).values() if scope}
        self.scopes = scopes
        self.bindings: dict[cst.CSTNode, list[Assignment]] = defaultdict(list)
        for scope in scopes:
            for assignment in scope.assignments:
                if isinstance(assignment, Assignment):
                    self.bindings[assignment.node].append(assignment)
        for node in _imports(wrapper.module):
            if isinstance(node, cst.Import):
                self._import(node)
            else:
                self._import_from(node)

    # -- helpers

    def _absolute(self, node: cst.ImportFrom) -> str:
        module = get_full_name_for_node(node.module) if node.module else ""
        level = len(node.relative)
        if not level:
            return module or ""
        package = self.package.split(".") if self.package else []
        base = package[: len(package) - (level - 1)]
        return ".".join(base + ([module] if module else []))

    def _spelled(self, node: cst.ImportFrom, target: str) -> str:
        """`target` as the import writes it: relative when the original was and the target is
        still inside the package that reaches."""
        level = len(node.relative)
        if not level:
            return target
        package = self.new_package.split(".") if self.new_package else []
        base = ".".join(package[: len(package) - (level - 1)])
        if base and target.startswith(base + "."):
            return "." * level + target[len(base) + 1 :]
        if base and target == base:
            return "." * level
        return target

    def _is_here(self, module: str) -> bool:
        return (
            self.plan.new_module(module) == self.new_module or module == self.old_module
        )

    def _binds_elsewhere(self, name: str, node: cst.CSTNode, home: str = "") -> bool:
        """Does the file bind `name` other than by `node`, or by an import of the same
        thing (`name` from a module whose `name` lives in `home`)?"""
        for scope in self.scopes:
            for assignment in scope.assignments[name]:
                if isinstance(assignment, Assignment) and (
                    assignment.node is node
                    or self._imports_from(assignment.node, name, home)
                ):
                    continue
                return True
        return False

    def _binds_module_elsewhere(
        self, name: str, node: cst.CSTNode, module: str
    ) -> bool:
        """Does another import in the file bind `name` to `module` (as it is after the
        move), where `node`'s uses see it: in its scope or one around it? Two modules
        merged into one: `goliath` and `goliath_features` both become `goliath`, which
        the file imports already. An import inside one function covers no other."""
        visible = self._scope_chain(node)
        return any(
            assignment.scope in visible
            and self._binds_to_module(assignment, name, module)
            for scope in self.scopes
            for assignment in scope.assignments[name]
            if not (isinstance(assignment, Assignment) and assignment.node is node)
        )

    def _binds_only_module_elsewhere(
        self, name: str, node: cst.CSTNode, module: str
    ) -> bool:
        """Is every other binding of `name` in the file an import of `module` (as it is
        after the move)? Then `name` naming `module` too is no clash."""
        return all(
            self._binds_to_module(assignment, name, module)
            for scope in self.scopes
            for assignment in scope.assignments[name]
            if not (isinstance(assignment, Assignment) and assignment.node is node)
        )

    def _binds_to_module(self, assignment, name: str, module: str) -> bool:
        """Is `assignment` a `from M import x` that binds `name` to `module`?"""
        other = assignment.node if isinstance(assignment, Assignment) else None
        if not isinstance(other, cst.ImportFrom) or isinstance(
            other.names, cst.ImportStar
        ):
            return False
        absolute = self._absolute(other)
        for alias in other.names:
            full = f"{absolute}.{get_full_name_for_node(alias.name)}"
            bound = (
                alias.asname.name.value
                if alias.asname and isinstance(alias.asname.name, cst.Name)
                else get_full_name_for_node(alias.name)
            )
            if bound == name and self.plan.new_module(full) == module:
                return True
        return False

    def _scope_chain(self, node: cst.CSTNode) -> list:
        """The scope `node` binds its names in, and every scope around it."""
        chain = []
        scope = self.bindings[node][0].scope if self.bindings[node] else None
        while scope is not None and scope not in chain:
            chain.append(scope)
            scope = scope.parent
        return chain

    def _imports_from(self, node: cst.CSTNode, name: str, home: str) -> bool:
        """Is `node` a `from M import name` whose name lives in `home` after the move?"""
        if not home or not isinstance(node, cst.ImportFrom):
            return False
        if isinstance(node.names, cst.ImportStar):
            return False
        absolute = self._absolute(node)
        return any(
            get_full_name_for_node(alias.name) == name
            and alias.asname is None
            and self.plan.home_of(absolute, name) == home
            for alias in node.names
        )

    def _already_imported(self, name: str, home: str) -> bool:
        return any(
            isinstance(assignment, Assignment)
            and self._imports_from(assignment.node, name, home)
            for scope in self.scopes
            for assignment in scope.assignments[name]
        )

    # -- import X / import X as Y

    def _import(self, node: cst.Import) -> None:
        kept: list[cst.ImportAlias] = []
        changed = False
        added: list[cst.BaseSmallStatement] = []
        for alias in node.names:
            dotted = get_full_name_for_node(alias.name) or ""
            new = self.plan.new_module(dotted)
            uses = [
                access.node
                for assignment in self.bindings[node]
                for access in assignment.references
                if assignment.name
                in (
                    {alias.asname.name.value}
                    if alias.asname and isinstance(alias.asname.name, cst.Name)
                    else {dotted, dotted.split(".")[0]}
                )
            ]
            if alias.asname is not None and self._names_moved_out_of(dotted):
                still_used = self._split_uses(dotted, uses, added)
                if not still_used:
                    changed = True
                    continue
            if new != dotted:
                changed = True
                if alias.asname is None:
                    for use in uses:
                        self._module_chain(use, dotted, new)
                kept.append(alias.with_changes(name=cst.parse_expression(new)))
            else:
                kept.append(alias)
        if changed:
            statements: list[cst.BaseSmallStatement] = []
            if kept:
                statements.append(
                    node.with_changes(
                        names=[
                            a.with_changes(comma=cst.MaybeSentinel.DEFAULT)
                            for a in kept
                        ]
                    )
                )
            self.rewrites.statements[node] = statements + added
        elif added:
            self.rewrites.statements[node] = [node, *added]

    def _module_chain(self, use: cst.CSTNode, dotted: str, new: str) -> None:
        """After `import a.b.c`, rewrite the `a.b.c` in `a.b.c.x` uses."""
        current: cst.CSTNode | None = use
        while current is not None:
            if get_full_name_for_node(current) == dotted:
                self.rewrites.expressions[current] = cst.parse_expression(new)
                return
            current = self._attribute_of(current)

    def _attribute_of(self, use: cst.CSTNode) -> cst.Attribute | None:
        """The `module.name` a use of a module binding is the start of."""
        parent = self.parents.get(use)
        if isinstance(parent, cst.Attribute) and parent.value is use:
            return parent
        return None

    # -- from M import a, b

    def _import_from(self, node: cst.ImportFrom) -> None:
        if isinstance(node.names, cst.ImportStar):
            absolute = self._absolute(node)
            new = self.plan.new_module(absolute)
            if new != absolute:
                spelled = self._spelled(node, new)
                self.rewrites.statements[node] = [
                    node.with_changes(
                        module=_module_expr(spelled), relative=_relative_dots(spelled)
                    )
                ]
            return
        absolute = self._absolute(node)
        if absolute == "__future__":
            return
        groups: dict[str, list[tuple[str, str | None]]] = {}
        changed = False
        added: list[cst.BaseSmallStatement] = []
        for alias in node.names:
            name = get_full_name_for_node(alias.name) or ""
            asname = (
                alias.asname.name.value
                if alias.asname and isinstance(alias.asname.name, cst.Name)
                else None
            )
            full = f"{absolute}.{name}" if absolute else name
            if self.plan.is_module(full) and not self._init_binds(absolute, name):
                new_full = self.plan.new_module(full)
                local = asname or name
                uses = [
                    access.node
                    for assignment in self.bindings[node]
                    if assignment.name == local
                    for access in assignment.references
                ]
                if self._is_here(full) and full != self.old_module:
                    # merged into this file: `module.x` is `x` now
                    changed = True
                    for use in uses:
                        attribute = self._attribute_of(use)
                        if attribute is None:
                            self.rewrites.conflicts.append(
                                f"`{local}`, merged into this module, is used bare"
                            )
                        else:
                            self.rewrites.expressions[attribute] = cst.Name(
                                attribute.attr.value
                            )
                    continue
                if self._names_moved_out_of(full):
                    still_used = self._split_uses(full, uses, added)
                    if not still_used:
                        changed = True
                        continue
                package, _, new_name = new_full.rpartition(".")
                if new_full != full:
                    changed = True
                if asname is None and new_name != name:
                    if self._binds_module_elsewhere(new_name, node, new_full):
                        # The file imports the merged module already: use that.
                        changed = True
                        for use in uses:
                            if isinstance(use, cst.Name):
                                self.rewrites.expressions[use] = cst.Name(new_name)
                        continue
                    if self._binds_elsewhere(
                        new_name, node
                    ) and not self._binds_only_module_elsewhere(
                        new_name, node, new_full
                    ):
                        self.rewrites.conflicts.append(
                            f"`{name}` becomes `{new_name}`, a name this file already uses"
                        )
                    for use in uses:
                        if isinstance(use, cst.Name):
                            self.rewrites.expressions[use] = cst.Name(new_name)
                groups.setdefault(package, []).append((new_name, asname))
                continue
            home = self.plan.home_of(absolute, name)
            if home == self.new_module:
                changed = True
                if asname and asname != name:
                    self.rewrites.conflicts.append(
                        f"`{name} as {asname}` now lives in this module"
                    )
                continue
            if home != absolute:
                changed = True
            groups.setdefault(home, []).append((name, asname))
        if not changed and not added:
            return
        statements: list[cst.BaseSmallStatement] = []
        for module, names in groups.items():
            statements.append(_import_from(self._spelled(node, module), names))
        self.rewrites.statements[node] = statements + added

    def _init_binds(self, package: str, name: str) -> bool:
        """Does package's __init__.py bind `name` itself (a re-export shadowing a module)?"""
        init = self.plan.root / package.replace(".", "/") / "__init__.py"
        if not init.is_file():
            return False
        tree = ast.parse(init.read_text(encoding="utf-8"))
        for statement in tree.body:
            if not isinstance(statement, ast.ImportFrom):
                continue
            # `from . import name` binds the submodule itself: no shadowing.
            from_itself = (statement.level == 1 and statement.module is None) or (
                statement.level == 0 and statement.module == package
            )
            for alias in statement.names:
                if (alias.asname or alias.name) != name:
                    continue
                if not (from_itself and alias.name == name):
                    return True
        return False

    def _names_moved_out_of(self, module: str) -> bool:
        return any(source == module for source, _ in self.plan.name_home)

    def _split_uses(
        self, module: str, uses: list[cst.CSTNode], added: list[cst.BaseSmallStatement]
    ) -> bool:
        """`module.Name` uses of a module whose names moved: each moved name is imported
        from its home and used bare. Returns whether the module itself is still used."""
        by_home: dict[str, list[str]] = defaultdict(list)
        still_used = False
        for use in uses:
            attribute = self._attribute_of(use)
            if attribute is None:
                still_used = True
                continue
            name = attribute.attr.value
            home = self.plan.name_home.get((module, name))
            if home is None:
                still_used = True
                continue
            if self._binds_elsewhere(name, attribute, home):
                self.rewrites.conflicts.append(
                    f"`{get_full_name_for_node(attribute)}` would become `{name}`, a name"
                    " this file already uses"
                )
            self.rewrites.expressions[attribute] = cst.Name(name)
            if (
                home != self.new_module
                and name not in by_home[home]
                and not self._already_imported(name, home)
            ):
                by_home[home].append(name)
        for home, names in by_home.items():
            if names:
                added.append(
                    _import_from(home, [(name, None) for name in sorted(names)])
                )
        return still_used


def _module_expr(dotted: str) -> cst.BaseExpression | None:
    stripped = dotted.lstrip(".")
    return cst.parse_expression(stripped) if stripped else None


def _relative_dots(dotted: str) -> list[cst.Dot]:
    return [cst.Dot() for _ in range(len(dotted) - len(dotted.lstrip(".")))]


def _plain_import_from(line: cst.CSTNode) -> str | None:
    """The module of a line that is only an absolute `from M import a, b as c`, with no
    comment in it; None for any other line."""
    if not isinstance(line, cst.SimpleStatementLine) or len(line.body) != 1:
        return None
    statement = line.body[0]
    if (
        not isinstance(statement, cst.ImportFrom)
        or statement.relative
        or isinstance(statement.names, cst.ImportStar)
        or statement.module is None
        or "#" in cst.Module([]).code_for_node(line)
    ):
        return None
    return get_full_name_for_node(statement.module)


def _imported_aliases(line: cst.SimpleStatementLine) -> list[tuple[str, str | None]]:
    statement = line.body[0]
    assert isinstance(statement, cst.ImportFrom)
    assert not isinstance(statement.names, cst.ImportStar)
    return [
        (
            get_full_name_for_node(alias.name) or "",
            (
                alias.asname.name.value
                if alias.asname and isinstance(alias.asname.name, cst.Name)
                else None
            ),
        )
        for alias in statement.names
    ]


def _imports(module: cst.Module) -> list[cst.Import | cst.ImportFrom]:
    found: list[cst.Import | cst.ImportFrom] = []

    class Collector(cst.CSTVisitor):
        def visit_Import(self, node: cst.Import) -> None:
            found.append(node)

        def visit_ImportFrom(self, node: cst.ImportFrom) -> None:
            found.append(node)

    module.visit(Collector())
    return found


class ReferenceRewriter(cst.CSTTransformer):
    def __init__(
        self, rewrites: Rewrites, text: "TextRewriter", merged_homes: set[str]
    ):
        self.rewrites = rewrites
        self.text = text
        self.merged_homes = merged_homes

    def leave_Module(self, original_node: cst.Module, updated_node: cst.Module):
        """Top-level `from M import ...` lines for one of the step's new modules become one
        line: a split leaves `from rules.abilities import Skill` next to
        `from rules.abilities import Ability`."""
        first: dict[str, int] = {}
        body = list(updated_node.body)
        keep: list[bool] = [True] * len(body)
        for index, line in enumerate(body):
            module = _plain_import_from(line)
            if module is None or module not in self.merged_homes:
                continue
            if module not in first:
                first[module] = index
                continue
            target = body[first[module]]
            assert isinstance(target, cst.SimpleStatementLine)
            names = list(
                dict.fromkeys(_imported_aliases(target) + _imported_aliases(line))
            )
            merged = _import_from(module, names)
            body[first[module]] = target.with_changes(body=[merged])
            keep[index] = False
        if all(keep):
            return updated_node
        return updated_node.with_changes(
            body=[line for line, kept in zip(body, keep) if kept]
        )

    def leave_Name(self, original_node: cst.Name, updated_node: cst.Name):
        return self.rewrites.expressions.get(original_node, updated_node)

    def leave_Attribute(
        self, original_node: cst.Attribute, updated_node: cst.Attribute
    ):
        return self.rewrites.expressions.get(original_node, updated_node)

    def leave_SimpleStatementLine(
        self,
        original_node: cst.SimpleStatementLine,
        updated_node: cst.SimpleStatementLine,
    ):
        body: list[cst.BaseSmallStatement] = []
        changed = False
        for original, updated in zip(original_node.body, updated_node.body):
            if original in self.rewrites.statements:
                body.extend(self.rewrites.statements[original])
                changed = True
            else:
                body.append(updated)
        if not changed:
            return updated_node
        if not body:
            return cst.RemoveFromParent()
        lines = [
            updated_node.with_changes(
                body=[statement.with_changes(semicolon=cst.MaybeSentinel.DEFAULT)],
                leading_lines=updated_node.leading_lines if index == 0 else [],
            )
            for index, statement in enumerate(body)
        ]
        return cst.FlattenSentinel(lines)

    def leave_SimpleString(
        self, original_node: cst.SimpleString, updated_node: cst.SimpleString
    ):
        value = self.text.rewrite(updated_node.value)
        return (
            updated_node
            if value == updated_node.value
            else updated_node.with_changes(value=value)
        )

    def leave_FormattedStringText(self, original_node, updated_node):
        value = self.text.rewrite(updated_node.value)
        return (
            updated_node
            if value == updated_node.value
            else updated_node.with_changes(value=value)
        )

    def leave_Comment(self, original_node: cst.Comment, updated_node: cst.Comment):
        value = self.text.rewrite(updated_node.value)
        return (
            updated_node
            if value == updated_node.value
            else updated_node.with_changes(value=value)
        )


# ---------------------------------------------------------------------------- text


def mentions_pattern(
    forms: Iterable[str], open_ended: Iterable[str] = ()
) -> re.Pattern[str]:
    """Any of `forms` as a whole path or name: not inside a longer one, so not followed
    by a name's letters (`core/dice.py` isn't `core/dice.pyc`). A form in `open_ended`
    (a folder that moves whole, `core/`) may be followed by anything: `core/x/y.py`."""
    open_ended = set(open_ended)
    alternatives = [
        re.escape(form) + ("" if form in open_ended else r"(?![\w-])")
        for form in sorted(forms, key=len, reverse=True)
    ]
    # Not the tail of a longer path either (`tests/content/x` isn't `content/x`); a
    # relative link's `../content/x` is.
    return re.compile(r"(?<![\w.\-])(?<![\w-][/\\])(?:" + "|".join(alternatives) + ")")


class TextRewriter:
    """Rewrites module paths in text: `core/dice.py`, `core\\dice.py`, `core.dice`, and a
    folder that moves whole (`core/`)."""

    def __init__(self, plan: Plan):
        forms: dict[str, str] = {}
        for old, new in plan.file_new.items():
            if old == new:
                continue
            forms[old] = new
            forms[old.replace("/", "\\")] = new.replace("/", "\\")
            if old.endswith(".py") and not old.endswith("__init__.py"):
                forms[_module_of(old)] = _module_of(new)
        # A removed module has no new path: its mentions stay, for a person to point at
        # wherever its names went (the leftover report lists them).
        for old in plan.removed:
            forms[old] = old
            forms[old.replace("/", "\\")] = old.replace("/", "\\")
            forms[_module_of(old)] = _module_of(old)
        # A folder that moves whole takes every path under it along. One whose files
        # scatter is rewritten only where it is named alone (`core/`); a path under it
        # that no file form caught is left, and listed.
        scattered = set(_scattered_folders(plan))
        open_ended: list[str] = []
        for old, new in plan.folder_new.items():
            slash, backslash = old + "/", old.replace("/", "\\") + "\\"
            forms[slash] = new + "/"
            forms[backslash] = new.replace("/", "\\") + "\\"
            if old not in scattered:
                # Its dotted names follow it too: `character_content.spells.lists`.
                dotted = dotted_of(old) + "."
                forms[dotted] = dotted_of(new) + "."
                open_ended += [slash, backslash, dotted]
            if "/" in old:
                # `model/ledger` and `model.ledger`; a top folder's bare name is a word.
                forms[old] = new
                forms[dotted_of(old)] = dotted_of(new)
        self.forms = forms
        self.pattern: re.Pattern[str] | None = (
            mentions_pattern(forms, open_ended) if forms else None
        )
        self.roots = {form.split("/")[0].split("\\")[0].split(".")[0] for form in forms}

    def rewrite(self, text: str) -> str:
        if self.pattern is None or not any(root in text for root in self.roots):
            return text
        return self.pattern.sub(lambda match: self.forms[match.group()], text)


# ---------------------------------------------------------------------------- the run


@dataclass(frozen=True)
class FileResult:
    old_path: str
    new_path: str
    old_text: str
    new_text: str
    conflicts: tuple[str, ...] = ()


def rewrite_python(
    plan: Plan, old_path: str, source: str, text: TextRewriter
) -> tuple[str, list[str]]:
    try:
        module = cst.parse_module(source)
    except cst.ParserSyntaxError as error:
        return source, [f"can't parse: {error.message}"]
    wrapper = MetadataWrapper(module)
    old_module = _module_of(old_path)
    new_module = _module_of(plan.new_path(old_path))
    analysis = ReferenceAnalysis(
        wrapper, plan, old_module, new_module, old_path.endswith("__init__.py")
    )
    new_source = wrapper.module.visit(
        ReferenceRewriter(analysis.rewrites, text, plan.new_homes())
    ).code
    return new_source, analysis.rewrites.conflicts


def merge_texts(path: str, parts: list[tuple[str, str]]) -> tuple[str, list[str]]:
    """One module from several (already rewritten): a docstring each, `__future__` imports
    first, every top-level import once, then the bodies in order. A name two of them define
    is a conflict."""
    docstrings: list[str] = []
    futures: list[str] = []
    imports: list[str] = []
    bodies: list[str] = []
    defined: dict[str, str] = {}
    conflicts: list[str] = []
    for old_path, text in parts:
        tree = ast.parse(text)
        lines = text.splitlines(keepends=True)
        body = list(tree.body)
        if (
            body
            and isinstance(body[0], ast.Expr)
            and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)
        ):
            docstrings.append(body[0].value.value.strip())
            body = body[1:]
        rest_start = None
        for statement in body:
            if (
                isinstance(statement, (ast.Import, ast.ImportFrom))
                and rest_start is None
            ):
                chunk = "".join(
                    lines[
                        statement.lineno - 1 : statement.end_lineno or statement.lineno
                    ]
                ).strip()
                if (
                    isinstance(statement, ast.ImportFrom)
                    and statement.module == "__future__"
                ):
                    futures.append(chunk)
                else:
                    imports.append(chunk)
            elif rest_start is None:
                # From its decorators and the comments right above it.
                rest_start = statement.lineno - 1
                decorators = getattr(statement, "decorator_list", [])
                if decorators:
                    rest_start = min(d.lineno for d in decorators) - 1
                while rest_start > 0 and lines[rest_start - 1].lstrip().startswith("#"):
                    rest_start -= 1
        if rest_start is not None:
            bodies.append("".join(lines[rest_start:]).strip("\n"))
        for name in _top_level_definitions(ast.parse(text)):
            if name in defined:
                conflicts.append(
                    f"{path}: `{name}` is defined in {defined[name]} and {old_path}"
                )
            defined[name] = old_path
    imported: dict[str, str] = {}  # name -> what it names
    unique_imports = []
    for line in dict.fromkeys(imports):
        unique_imports.append(line)
        for name, source in _bindings(line):
            if imported.setdefault(name, source) != source:
                conflicts.append(
                    f"{path}: `{name}` is imported as {imported[name]} and {source}"
                )
    for name in sorted(set(imported) & set(defined)):
        conflicts.append(f"{path}: `{name}` is imported and defined")
    text = ""
    if docstrings:
        text += '"""' + "\n\n".join(docstrings) + '\n"""\n\n'
    if futures:
        text += "\n".join(dict.fromkeys(futures)) + "\n\n"
    if unique_imports:
        text += "\n".join(unique_imports) + "\n\n\n"
    text += "\n\n\n".join(bodies) + "\n"
    return text, conflicts


def _bindings(import_line: str) -> list[tuple[str, str]]:
    """(name, what it names) for each name an import line binds."""
    statement = ast.parse(import_line).body[0]
    if isinstance(statement, ast.Import):
        return [
            (
                (a.asname, a.name)
                if a.asname
                else (a.name.split(".")[0], a.name.split(".")[0])
            )
            for a in statement.names
        ]
    assert isinstance(statement, ast.ImportFrom)
    module = "." * statement.level + (statement.module or "")
    return [(a.asname or a.name, f"{module}.{a.name}") for a in statement.names]


_worker_plan: Plan | None = None


def _start_worker(plan: Plan) -> None:
    global _worker_plan
    _worker_plan = plan


def _rewrite_one(item: tuple[str, str]) -> tuple[str, str, list[str]]:
    """One file's new text and conflicts, in a worker process: parsing every file one by one
    takes minutes."""
    path, content = item
    assert _worker_plan is not None
    text = TextRewriter(_worker_plan)
    if not path.endswith(".py"):
        return path, text.rewrite(content), []
    if not content.strip():
        return path, content, []
    new, found = rewrite_python(_worker_plan, path, content, text)
    return path, new, found


@dataclass
class Outcome:
    plan: Plan
    results: list[FileResult]
    conflicts: list[str]
    new_cycles: list[list[str]]
    leftovers: list[str]


def compute(root: Path, step: StepMap) -> Outcome:
    files = tracked_files(root)
    plan = build_plan(root, step, files)
    text = TextRewriter(plan)
    texts: dict[str, str] = {}
    for path in files:
        if path in NOT_REWRITTEN or path in LOCKED_LOGS:
            continue
        if path.endswith(".py") or is_text_file(path):
            content = read_text(root, path)
            if content is not None:
                texts[path] = content
    originals = dict(texts)
    move_names(plan, step, texts)
    for created in plan.created:
        plan.file_new.setdefault(created, created)

    conflicts: list[str] = []
    rewritten: dict[str, str] = {}
    with ProcessPoolExecutor(initializer=_start_worker, initargs=(plan,)) as pool:
        for path, new, found in pool.map(
            _rewrite_one, list(texts.items()), chunksize=16
        ):
            rewritten[path] = new
            conflicts += [f"{path}: {reason}" for reason in found]

    results: list[FileResult] = []
    merged_sources = {old for olds in plan.merged.values() for old in olds}
    for new_path, olds in plan.merged.items():
        merged, found = merge_texts(new_path, [(old, rewritten[old]) for old in olds])
        conflicts += found
        results.append(
            FileResult(olds[0], new_path, originals.get(olds[0], ""), merged)
        )
    for path, new in rewritten.items():
        if path in merged_sources:
            continue
        old = originals.get(path, "")
        new_path = plan.new_path(path)
        if new != old or new_path != path:
            results.append(FileResult(path, new_path, old, new))

    new_cycles = cycles_added(plan, originals, results)
    leftovers = leftover_mentions(plan, results, originals)
    return Outcome(plan, results, conflicts, new_cycles, leftovers)


# ---------------------------------------------------------------------------- cycles


def import_graph(modules: dict[str, str], known: set[str]) -> dict[str, set[str]]:
    """Each module's imports among `known`, also those inside functions."""
    graph: dict[str, set[str]] = {}
    for module, source in modules.items():
        edges: set[str] = set()
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        package = module.rpartition(".")[0]
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    edges.add(alias.name)
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    parts = package.split(".") if package else []
                    parts = parts[: len(parts) - (node.level - 1)]
                    base = ".".join([*parts, base] if base else parts)
                for alias in node.names:
                    candidate = f"{base}.{alias.name}"
                    edges.add(candidate if candidate in known else base)
        graph[module] = {edge for edge in edges if edge in known and edge != module}
    return graph


def strongly_connected(graph: dict[str, set[str]]) -> list[set[str]]:
    """Tarjan's components with more than one module."""
    index: dict[str, int] = {}
    low: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    found: list[set[str]] = []
    counter = [0]
    sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))

    def visit(node: str) -> None:
        index[node] = low[node] = counter[0]
        counter[0] += 1
        stack.append(node)
        on_stack.add(node)
        for target in graph.get(node, ()):
            if target not in index:
                visit(target)
                low[node] = min(low[node], low[target])
            elif target in on_stack:
                low[node] = min(low[node], index[target])
        if low[node] == index[node]:
            component = set()
            while True:
                member = stack.pop()
                on_stack.discard(member)
                component.add(member)
                if member == node:
                    break
            if len(component) > 1:
                found.append(component)

    for node in sorted(graph):
        if node not in index:
            visit(node)
    return found


def cycles_added(
    plan: Plan, originals: dict[str, str], results: list[FileResult]
) -> list[list[str]]:
    """Cycles among the new modules that no cycle of today's, renamed, accounts for."""
    old_modules = {
        _module_of(path): text
        for path, text in originals.items()
        if path.endswith(".py")
    }
    before = strongly_connected(import_graph(old_modules, set(old_modules)))
    new_texts = {path: text for path, text in originals.items() if path.endswith(".py")}
    changed = {result.old_path: result for result in results}
    merged_sources = {old for olds in plan.merged.values() for old in olds}
    new_modules: dict[str, str] = {}
    for path, text in new_texts.items():
        if path in merged_sources and path not in changed:
            continue
        result = changed.get(path)
        new_path = result.new_path if result else path
        new_text = result.new_text if result else text
        if new_text.strip() or path not in plan.removed:
            new_modules[_module_of(new_path)] = new_text
    for result in results:
        if result.old_path not in new_texts and result.new_path.endswith(".py"):
            new_modules[_module_of(result.new_path)] = result.new_text
    after = strongly_connected(import_graph(new_modules, set(new_modules)))
    renamed_before = [
        {plan.new_module(module) for module in component} for component in before
    ]
    added = []
    for component in after:
        if not any(component <= old for old in renamed_before):
            added.append(sorted(component))
    return added


# ---------------------------------------------------------------------------- the report


def leftover_mentions(
    plan: Plan, results: list[FileResult], originals: dict[str, str]
) -> list[str]:
    """Old paths and loaders by name still in the new texts, for a person to check."""
    gone = set()
    for old, new in plan.file_new.items():
        if old != new:
            gone.add(old)
            if old.endswith(".py"):
                gone.add(_module_of(old))
    for path in plan.removed:
        gone.add(path)
        gone.add(_module_of(path))
    for folder in _scattered_folders(plan):
        # Only a folder the step empties is gone: `content/` keeps what stays in it.
        inside = [path for path in plan.files if path.startswith(folder + "/")]
        if all(not plan.new_path(path).startswith(folder + "/") for path in inside):
            gone.add(folder + "/")
    if not gone:
        return []
    pattern = mentions_pattern(gone, [g for g in gone if g.endswith("/")])
    # A moved file is read at its new path only (a merge's other sources included).
    texts = {
        path: text for path, text in originals.items() if plan.new_path(path) == path
    }
    for result in results:
        texts.pop(result.old_path, None)
        texts[result.new_path] = result.new_text
    found = []
    for path, text in sorted(texts.items()):
        for number, line in enumerate(text.splitlines(), start=1):
            if pattern.search(line) or (
                path.endswith(".py")
                and LOADS_BY_NAME.search(line)
                and "import_module" in line
            ):
                found.append(f"{path}:{number}: {line.strip()[:140]}")
    return found


def _scattered_folders(plan: Plan) -> list[str]:
    """Folders whose files move, but not together under one new folder."""
    folders: dict[str, set[str]] = defaultdict(set)
    for old, new in plan.file_new.items():
        if old == new:
            continue
        folder = parent_of(old)
        while folder:
            relative = old[len(folder) + 1 :]
            folders[folder].add(
                new[: -len(relative)] if new.endswith(relative) else "*"
            )
            folder = parent_of(folder)
    return sorted(f for f, news in folders.items() if len(news) > 1 or "*" in news)


# ---------------------------------------------------------------------------- apply


def backup_folder() -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return Path(tempfile.gettempdir()) / f"move_modules_backup_{stamp}"


def apply(
    root: Path,
    step_name: str,
    map_file: Path,
    dry_run: bool,
    show_diff: bool,
    allow_dirty: bool,
) -> int:
    step = load_step(map_file, step_name)
    outcome = compute(root, step)
    plan = outcome.plan
    moved = {old: new for old, new in plan.file_new.items() if old != new}
    print(
        f"Step {step_name}: {len(moved)} files move, {len(plan.merged)} merges, "
        f"{len(plan.name_home)} names move, {len(plan.removed)} modules removed."
    )
    print(f"{len(outcome.results)} files change.")
    if show_diff:
        for result in outcome.results:
            sys.stdout.writelines(
                difflib.unified_diff(
                    result.old_text.splitlines(keepends=True),
                    result.new_text.splitlines(keepends=True),
                    fromfile=result.old_path,
                    tofile=result.new_path,
                )
            )
    tracked = set(_git(root, "ls-files", "-z").split("\0"))
    touched = {r.old_path for r in outcome.results} | set(moved)
    dirty = sorted(dirty_files(root) & touched & tracked) if not allow_dirty else []
    for kind, items in (
        ("Conflicts", outcome.conflicts),
        ("New import cycles", [" <-> ".join(c) for c in outcome.new_cycles]),
        ("Uncommitted changes in files this run touches", dirty),
    ):
        if items:
            print(f"{kind}:")
            for item in items:
                print(f"  {item}")
    if outcome.leftovers:
        print("Left for a person to check (old paths, loaders by name):")
        for line in outcome.leftovers:
            print(f"  {line}")
    if dry_run or outcome.conflicts or outcome.new_cycles or dirty:
        print("Dry run: nothing changed." if dry_run else "Stopped: nothing changed.")
        return 0 if dry_run else 1

    _move_files(root, plan, tracked)
    for result in outcome.results:
        target = root / result.new_path
        target.parent.mkdir(parents=True, exist_ok=True)
        if result.new_text == "" and result.old_path in plan.removed:
            continue
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(result.new_text)
    for created in plan.created:
        if (root / created).exists():
            _git(root, "add", "--", created)
    _rewrite_locked_logs(root, plan)
    _remove_empty_folders(root, plan)
    mark_done(map_file, step_name)
    print(f"Done: step {step_name}.")
    return 0


def _move_files(root: Path, plan: Plan, tracked: set[str]) -> None:
    backup: Path | None = None
    # A merge keeps one source as the file: the target itself when it is one of them
    # (merged in place), else the first. The rest are removed.
    merged_rest = {
        old
        for new, olds in plan.merged.items()
        for old in olds
        if old != (new if new in olds else olds[0])
    }
    for old, new in sorted(plan.file_new.items()):
        if old == new or not (root / old).exists():
            continue
        if old in merged_rest or old in plan.removed:
            # Forced: its text, uncommitted edits included, is in the merged result
            # already (--allow-dirty), and git refuses to remove an edited file.
            _git(root, "rm", "-q", "-f", "--", old)
            continue
        (root / new).parent.mkdir(parents=True, exist_ok=True)
        if old in tracked:
            if old.lower() == new.lower():
                _git(root, "mv", "--", old, old + ".moving")
                _git(root, "mv", "--", old + ".moving", new)
            else:
                _git(root, "mv", "--", old, new)
        else:
            if backup is None:
                backup = backup_folder()
                print(f"Untracked files backed up to {backup}")
            copy = backup / old
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / old, copy)
            shutil.move(str(root / old), str(root / new))
    for path in plan.removed:
        if (root / path).exists():
            _git(root, "rm", "-q", "-f", "--", path)


def _remove_empty_folders(root: Path, plan: Plan) -> None:
    folders = {parent_of(old) for old in plan.file_new} | set(plan.folder_new)
    for folder in sorted(folders, key=len, reverse=True):
        path = root / folder
        if not folder or not path.is_dir():
            continue
        shutil.rmtree(path / "__pycache__", ignore_errors=True)
        try:
            path.rmdir()
        except OSError:
            pass


def _rewrite_locked_logs(root: Path, plan: Plan) -> None:
    text = TextRewriter(plan)
    issues = issues_module()
    for name in sorted(LOCKED_LOGS):
        path = root / name
        if not path.exists():
            continue
        with issues.Lock(path):
            old = path.read_text(encoding="utf-8")
            new = text.rewrite(old)
            if new != old:
                issues.write_atomically(path, new)


def check(map_file: Path) -> int:
    data = json.loads(map_file.read_text(encoding="utf-8"))
    pending = [step for step in data["steps"] if step not in data.get("done", [])]
    print(f"{len(pending)} steps pending: {', '.join(pending) or '-'}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[3]
    )
    parser.add_argument("--map", type=Path, default=MAP_FILE)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("apply", help="apply one step of the map")
    run.add_argument("--step", required=True)
    run.add_argument("--dry-run", action="store_true")
    run.add_argument("--diff", action="store_true")
    run.add_argument("--allow-dirty", action="store_true")
    commands.add_parser("check", help="list the steps still to apply")
    args = parser.parse_args()
    try:
        if args.command == "apply":
            sys.exit(
                apply(
                    args.root.resolve(),
                    args.step,
                    args.map,
                    args.dry_run,
                    args.diff,
                    args.allow_dirty,
                )
            )
        sys.exit(check(args.map))
    except MoveError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
