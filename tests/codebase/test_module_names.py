"""Every module and package folder is named the PEP 8 way: lowercase, words
joined by `_` (Notes/naming-convention-plan.md). `rules/dice.py`,
`character_content/features/`, `combat/monsters/cr_5/`.

Folders that hold no Python (`Notes/`, `SourceTexts/`, `Guides/`) are not
packages, so the rule doesn't cover them. `.claude/` is Claude Code's: its
skill and agent folders are named by Claude Code, so only the skills'
scripts are checked there.
"""

import os
import re
from pathlib import Path

from tests._paths import REPO_ROOT

# A leading underscore marks a private module (`_paths.py`, `_template.py`)
# and the names Python sets (`__init__.py`, `__main__.py`) have two.
PEP8_NAME = re.compile(r"_*[a-z][a-z0-9_]*")

SKIPPED_DIRS = {".claude", ".git", ".venv", "venv", "Output", "__pycache__"}

FIX = (
    "rename it to lowercase with underscores (an acronym is one word: `ui`, "
    "`dnd2024`): add it to rename_map.json with "
    "`python .claude/skills/coding-guidelines/rename_modules.py make-map --update`, "
    "then `apply` it, which rewrites every import"
)


def _python_files() -> list[Path]:
    """Every .py file of the code, tests and the skills' scripts."""
    files = []
    for folder, subfolders, names in os.walk(REPO_ROOT):
        subfolders[:] = [name for name in subfolders if name not in SKIPPED_DIRS]
        files += [Path(folder, name) for name in names if name.endswith(".py")]
    files += REPO_ROOT.glob(".claude/skills/*/*.py")
    return sorted(files)


def _relative(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def test_every_module_name_is_lowercase_with_underscores():
    offenders = [
        _relative(path)
        for path in _python_files()
        if not PEP8_NAME.fullmatch(path.stem)
    ]
    assert offenders == [], f"{offenders}: {FIX}"


def test_every_package_folder_name_is_lowercase_with_underscores():
    code_files = [
        path for path in _python_files() if not _relative(path).startswith(".claude/")
    ]
    folders = {
        folder
        for path in code_files
        for folder in path.relative_to(REPO_ROOT).parents
        if folder != Path(".")
    }
    offenders = sorted(
        folder.as_posix() for folder in folders if not PEP8_NAME.fullmatch(folder.name)
    )
    assert offenders == [], f"folders {offenders}: {FIX}"


def test_the_name_rule_rejects_what_pep8_rejects():
    """The pattern itself: PascalCase, dashes and dots fail, `_` and digits pass."""
    accepted = [
        "dice",
        "attack_rolls",
        "cr_5",
        "y2024_bard_valor_clover",
        "__init__",
        "_paths",
    ]
    rejected = [
        "Dice",
        "CharacterBuilder",
        "CR_5",
        "D20-Tests",
        "combat-effects",
        "dnd.5e",
    ]
    assert [name for name in accepted if not PEP8_NAME.fullmatch(name)] == []
    assert [name for name in rejected if PEP8_NAME.fullmatch(name)] == []
