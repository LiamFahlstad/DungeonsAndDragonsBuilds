"""The tests/ tree mirrors the code (Notes/done/test-layout-plan.md): every test
file sits in a subfolder named after the code it tests, every folder is a
package so two test files may share a name, and no test imports another
test file (shared parts live in the helpers at the top of tests/)."""

import ast

from tests._paths import REPO_ROOT

TESTS = REPO_ROOT / "tests"


def _test_files():
    return sorted(
        path
        for path in TESTS.rglob("test_*.py")
        if "snapshots" not in path.relative_to(TESTS).parts
    )


def test_no_test_file_sits_directly_in_tests():
    loose = sorted(path.name for path in TESTS.glob("test_*.py"))
    assert loose == [], (
        f"{loose}: put each in the tests/ folder that mirrors the code it tests"
        " (Notes/done/test-layout-plan.md)"
    )


def test_every_folder_with_tests_is_a_package():
    folders = {
        folder
        for path in _test_files()
        for folder in [path.parent, *path.parent.parents]
        if folder.is_relative_to(TESTS)
    }
    missing = sorted(
        folder.relative_to(REPO_ROOT).as_posix()
        for folder in folders
        if not (folder / "__init__.py").exists()
    )
    assert missing == [], f"add an empty __init__.py to: {missing}"


def _is_test_module(name: str) -> bool:
    """`tests.combat.fight.test_auras`: a test file, not a helper."""
    return name.startswith("tests.") and name.rsplit(".", 1)[-1].startswith("test_")


def _imported_modules(tree: ast.AST):
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            yield node.lineno, node.module
        elif isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name


def test_no_test_imports_another_test_file():
    offenders = [
        f"{path.relative_to(REPO_ROOT).as_posix()}:{line} {name}"
        for path in _test_files()
        for line, name in _imported_modules(ast.parse(path.read_text(encoding="utf-8")))
        if _is_test_module(name)
    ]
    message = "move what they share into a helper at the top of tests/"
    assert offenders == [], f"{offenders}: {message}"


# Test folders that test the repo as a whole, its tooling, or hold golden files,
# rather than one code folder.
NOT_A_CODE_FOLDER = {"codebase", "tooling", "snapshots"}
# Test folders with no code folder of the same path (Notes/done/test-layout-plan.md,
# Phase 2): the combat UI's battle map, whose code is spread over combat/ui/
# (arena_view.py, arena_mixin.py, map_painter.py). This list may only shrink.
NOT_MIRRORED = {"combat/ui/arena"}


def _test_folders():
    for folder in sorted(TESTS.rglob("*")):
        relative = folder.relative_to(TESTS)
        if not folder.is_dir() or relative.parts[0] in NOT_A_CODE_FOLDER:
            continue
        if any(part.startswith(("_", ".")) for part in relative.parts):
            continue
        # A folder git removed can linger holding only __pycache__.
        if not any(folder.glob("*.py")):
            continue
        yield relative.as_posix()


def test_each_test_folder_names_a_code_folder():
    """tests/<path>/ tests the code in <path>/, at every depth: the tests for
    content/classes/cleric/subclasses/ are in
    tests/content/classes/cleric/subclasses/. A folder renamed or removed in the
    code is renamed or removed here too (Notes/done/test-layout-plan.md, Phase 2)."""
    stale = [
        folder
        for folder in _test_folders()
        if folder not in NOT_MIRRORED and not (REPO_ROOT / folder).is_dir()
    ]
    assert stale == [], f"{stale}: name each after the code folder it tests"


def test_the_unmirrored_folders_still_exist():
    """An entry of NOT_MIRRORED whose folder is gone or now mirrors the code
    leaves the list."""
    folders = set(_test_folders())
    outdated = sorted(
        folder
        for folder in NOT_MIRRORED
        if folder not in folders or (REPO_ROOT / folder).is_dir()
    )
    assert outdated == [], f"{outdated}: remove from NOT_MIRRORED"
