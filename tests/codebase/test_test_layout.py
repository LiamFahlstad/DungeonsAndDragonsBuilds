"""The tests/ tree mirrors the code (Notes/test-layout-plan.md): every test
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
        " (Notes/test-layout-plan.md)"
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
# Topics of the fight with a test folder of their own (the test-layout plan's
# choice): the Use / Cast picker (combat/fight/picker/) and the triggers
# (spread over combat/fight/). This list may only shrink.
COMBAT_TOPICS = {"picker", "triggers"}


def test_each_test_folder_names_a_code_folder():
    """tests/<x>/ tests the code in <x>/, and tests/combat/<y>/ the code in
    combat/<y>/: a folder renamed in the code is renamed here too
    (Notes/folder-structure-plan.md, Step 10)."""
    stale = []
    for folder in sorted(TESTS.iterdir()):
        if not folder.is_dir() or folder.name.startswith(("_", ".")):
            continue
        if folder.name in NOT_A_CODE_FOLDER:
            continue
        if not (REPO_ROOT / folder.name).is_dir():
            stale.append(folder.name)
            continue
        if folder.name == "combat":
            stale += [
                f"combat/{sub.name}"
                for sub in sorted(folder.iterdir())
                if sub.is_dir()
                and not sub.name.startswith(("_", "."))
                and sub.name not in COMBAT_TOPICS
                and not (REPO_ROOT / "combat" / sub.name).is_dir()
            ]
    assert stale == [], f"{stale}: name each after the code folder it tests"
