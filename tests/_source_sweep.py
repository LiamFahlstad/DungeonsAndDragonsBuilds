"""The one place tests scan the source for what a package defines
(Notes/active/explicit-over-implicit-plan.md, rule 3).

App code never finds classes or functions by walking folders: it reads an
explicit list (a module's SPELLS, MONSTERS, ...). A test uses these helpers
to check that such a list is complete, or to check a claim about every class
written under a package. A completeness test fails by naming what's missing
and the list it belongs in."""

import importlib
import inspect
from types import FunctionType, ModuleType

from tests._paths import REPO_ROOT


def modules_under(package: str) -> tuple[ModuleType, ...]:
    """Every module of `package` (a dotted name such as "content.species")
    and its subpackages, the package's own `__init__` included, imported and
    in path order."""
    folder = REPO_ROOT.joinpath(*package.split("."))
    modules = []
    for path in sorted(folder.rglob("*.py")):
        parts = path.relative_to(REPO_ROOT).with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        modules.append(importlib.import_module(".".join(parts)))
    return tuple(modules)


def _is_public(name: str) -> bool:
    return not name.startswith("_")


def classes_defined_in(module: ModuleType, base: type) -> tuple[type, ...]:
    """The public, non-abstract subclasses of `base` (not `base` itself)
    that `module` defines, not those it imports, in definition order."""
    return tuple(
        value
        for name, value in vars(module).items()
        if isinstance(value, type)
        and issubclass(value, base)
        and value is not base
        and value.__module__ == module.__name__
        and _is_public(name)
        and not inspect.isabstract(value)
    )


def classes_defined_under(package: str, base: type) -> tuple[type, ...]:
    """`classes_defined_in` over every module under `package`."""
    return tuple(
        cls
        for module in modules_under(package)
        for cls in classes_defined_in(module, base)
    )


def functions_defined_under(package: str) -> tuple[FunctionType, ...]:
    """The public functions every module under `package` defines, not those
    it imports, in path and definition order."""
    return tuple(
        value
        for module in modules_under(package)
        for name, value in vars(module).items()
        if isinstance(value, FunctionType)
        and value.__module__ == module.__name__
        and _is_public(name)
    )
