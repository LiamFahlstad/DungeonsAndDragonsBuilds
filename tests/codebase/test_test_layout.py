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


def test_no_test_imports_another_test_file():
    offenders = []
    for path in _test_files():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            elif isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            else:
                continue
            for name in names:
                if name.startswith("tests.") and name.rsplit(".", 1)[-1].startswith(
                    "test_"
                ):
                    offenders.append(
                        f"{path.relative_to(REPO_ROOT).as_posix()}:{node.lineno} {name}"
                    )
    assert offenders == [], (
        f"{offenders}: move what they share into a helper at the top of tests/"
    )
