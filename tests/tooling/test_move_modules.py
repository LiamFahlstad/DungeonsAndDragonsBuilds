"""move_modules.py (the coding-guidelines skill) moves, merges and splits modules in a small
git repo of its own, and rewrites every reference (Notes/done/folder-structure-plan.md, Step 1).
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from tests._paths import REPO_ROOT

SCRIPT = REPO_ROOT / ".claude" / "skills" / "coding-guidelines" / "move_modules.py"


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def make_repo(root: Path, files: dict[str, str]) -> Path:
    for path, text in files.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "test")
    _git(root, "config", "core.autocrlf", "false")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "start")
    return root


def run_step(root: Path, step: dict, *flags: str) -> subprocess.CompletedProcess:
    map_file = root.parent / f"{root.name}_map.json"
    map_file.write_text(
        json.dumps({"steps": {"s": step}, "done": []}), encoding="utf-8"
    )
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), "--map", str(map_file)]
        + ["apply", "--step", "s", *flags],
        capture_output=True,
        text=True,
        timeout=120,
    )


def read(root: Path, path: str) -> str:
    return (root / path).read_text(encoding="utf-8")


def imports_cleanly(root: Path, module: str) -> None:
    result = subprocess.run(
        [sys.executable, "-c", f"import {module}"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_a_moved_module_is_imported_from_its_new_place(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "old/__init__.py": "",
            "old/dice.py": "def roll():\n    return 4\n",
            "old/user.py": "from .dice import roll\n\nX = roll()\n",
            "app.py": (
                "import old.dice\n"
                "from old import dice\n"
                "from old.dice import roll\n\n"
                "# old/dice.py rolls\n"
                "A = old.dice.roll() + dice.roll() + roll()\n"
            ),
            "README.md": "See `old/dice.py` and `old.dice`.\n",
        },
    )
    result = run_step(root, {"moves": {"old/dice.py": "rules/dice.py"}})
    assert result.returncode == 0, result.stdout + result.stderr

    assert not (root / "old" / "dice.py").exists()
    assert "def roll" in read(root, "rules/dice.py")
    app = read(root, "app.py")
    assert "import rules.dice\n" in app
    assert "from rules import dice\n" in app
    assert "from rules.dice import roll\n" in app
    assert "rules.dice.roll()" in app
    assert "# rules/dice.py rolls" in app
    # A relative import whose target left the package becomes absolute.
    assert "from rules.dice import roll" in read(root, "old/user.py")
    assert read(root, "README.md") == "See `rules/dice.py` and `rules.dice`.\n"
    (root / "rules" / "__init__.py").write_text("")
    imports_cleanly(root, "app")


def test_a_folder_moves_whole_with_its_untracked_files(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            ".gitignore": "camp/logs/\n",
            "camp/__init__.py": "",
            "camp/encounters.py": "NAME = 'camp'\n",
            "run.py": "from camp.encounters import NAME\n",
        },
    )
    (root / "camp" / "logs").mkdir()
    (root / "camp" / "logs" / "fight.json").write_text("{}")
    result = run_step(root, {"moves": {"camp": "campaigns/camp"}})
    assert result.returncode == 0, result.stdout + result.stderr

    assert (root / "campaigns" / "camp" / "logs" / "fight.json").read_text() == "{}"
    assert not (root / "camp").exists()
    assert "from campaigns.camp.encounters import NAME" in read(root, "run.py")
    assert "backed up" in result.stdout


def test_a_file_importing_both_merged_modules_keeps_one_import(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "species/__init__.py": "",
            "species/goliath.py": "BUILDER = 'goliath'\n",
            "features/__init__.py": "",
            "features/goliath_features.py": "TRAIT = 'stone'\n",
            "features/boons.py": "BOON = 1\n",
            "build.py": (
                "from species import goliath\n"
                "from features import goliath_features\n"
                "from features import boons as renamed_boons\n\n"
                "X = (goliath.BUILDER, goliath_features.TRAIT, renamed_boons.BOON)\n"
            ),
        },
    )
    step = {
        "moves": {
            "features/goliath_features.py": "species/goliath.py",
            "species/goliath.py": "species/goliath.py",
            "features/boons.py": "feats/renamed_boons.py",
        }
    }
    result = run_step(root, step)
    assert result.returncode == 0, result.stdout + result.stderr

    build = read(root, "build.py")
    assert build.count("import goliath") == 1
    assert "goliath_features" not in build
    assert "X = (goliath.BUILDER, goliath.TRAIT, renamed_boons.BOON)" in build
    # An alias the move makes equal to the name goes.
    assert "from feats import renamed_boons\n" in build
    imports_cleanly(root, "build")


def test_a_package_init_follows_a_sibling_renamed_as_its_folder_moves(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "items/__init__.py": "",
            "items/items/__init__.py": "from .weapons import Net\n",
            "items/items/weapons.py": "Net = 'net'\n",
            # A package of the same name one level up: `.weapons` must not reach it.
            "items/weapons/__init__.py": "",
        },
    )
    step = {
        "moves": {
            "items/items": "items/gear",
            "items/items/weapons.py": "items/gear/weapon_items.py",
        }
    }
    result = run_step(root, step)
    assert result.returncode == 0, result.stdout + result.stderr

    assert read(root, "items/gear/__init__.py") == "from .weapon_items import Net\n"
    imports_cleanly(root, "items.gear")


def test_paths_under_a_moved_folder_follow_it_and_a_scattered_folder_is_listed(
    tmp_path,
):
    root = make_repo(
        tmp_path / "repo",
        {
            "model/ledger/parts.py": "X = 1\n",
            "model/view.py": "Y = 2\n",
            "notes.md": (
                "The parts are in model/ledger/, see model/ledger/parts.py and"
                " `model/ledger`.\nThe rest of model/ is model/view.py and"
                " model/gone/.\nImport model.ledger.parts.\n"
            ),
        },
    )
    step = {
        "moves": {
            "model/ledger": "engine/ledger",
            "model/view.py": "engine/character/view.py",
        }
    }
    result = run_step(root, step)
    assert result.returncode == 0, result.stdout + result.stderr

    notes = read(root, "notes.md")
    assert "The parts are in engine/ledger/, see engine/ledger/parts.py and" in notes
    assert "`engine/ledger`" in notes
    assert "engine/character/view.py" in notes
    assert "Import engine.ledger.parts." in notes
    # model/ scatters: a path under it no file form caught stays, and is listed.
    assert "model/gone/" in notes
    assert "notes.md:2" in result.stdout


def test_a_folder_that_keeps_files_is_not_listed_as_gone(tmp_path):
    """A move inside `pkg/` scatters it, but `pkg/` stays: a mention of what stays in
    it is no leftover."""
    root = make_repo(
        tmp_path / "repo",
        {
            "pkg/a/x.py": "X = 1\n",
            "pkg/stays.py": "S = 1\n",
            "notes.md": "See pkg/stays.py.\n",
        },
    )
    result = run_step(root, {"moves": {"pkg/a/x.py": "pkg/b/x.py"}})
    assert result.returncode == 0, result.stdout + result.stderr
    assert "notes.md:1" not in result.stdout


def test_a_merged_part_keeps_the_decorators_of_its_first_class(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "a.py": "A = 1\n",
            "b.py": (
                "import functools\n\n\n"
                "# The level class.\n"
                "@functools.total_ordering\n"
                "class B:\n    pass\n"
            ),
        },
    )
    result = run_step(root, {"moves": {"a.py": "ab.py", "b.py": "ab.py"}})
    assert result.returncode == 0, result.stdout + result.stderr
    assert "# The level class.\n@functools.total_ordering\nclass B:" in read(
        root, "ab.py"
    )


def test_a_merge_takes_a_source_with_uncommitted_edits_when_allowed(tmp_path):
    root = make_repo(tmp_path / "repo", {"a.py": "A = 1\n", "b.py": "B = 1\n"})
    (root / "b.py").write_text("B = 2\n", encoding="utf-8", newline="\n")
    result = run_step(
        root, {"moves": {"a.py": "ab.py", "b.py": "ab.py"}}, "--allow-dirty"
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "B = 2" in read(root, "ab.py")
    assert not (root / "b.py").exists()


def test_an_import_inside_a_function_does_not_cover_a_module_level_one(tmp_path):
    """`x_features` at module level and `x` inside one function merge into `x`: the
    module-level import stays, for the other functions."""
    root = make_repo(
        tmp_path / "repo",
        {
            "p/x_features.py": "F = 1\n",
            "p/x.py": "L = 1\n",
            "t.py": (
                "from p import x_features\n\n\n"
                "def one():\n    from p import x\n\n    return x.L\n\n\n"
                "def two():\n    return x_features.F\n"
            ),
        },
    )
    result = run_step(
        root, {"moves": {"p/x_features.py": "q/x.py", "p/x.py": "q/x.py"}}
    )
    assert result.returncode == 0, result.stdout + result.stderr
    text = read(root, "t.py")
    assert text.startswith("from q import x\n"), text
    assert "return x.F" in text


def test_a_merge_whose_parts_import_one_name_from_two_places_stops(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "f.py": "class Spells:\n    pass\n",
            "lib.py": "",
            "a.py": "from f import Spells\n\nA = Spells()\n",
            "b.py": "import lib as Spells\n\nB = Spells\n",
        },
    )
    result = run_step(root, {"moves": {"a.py": "ab.py", "b.py": "ab.py"}})
    assert result.returncode == 1
    assert "`Spells` is imported as f.Spells and lib" in result.stdout


def test_a_longer_path_ending_in_a_moved_folder_is_not_rewritten(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "combat/monsters/a.py": "A = 1\n",
            "notes.md": "See combat/monsters/a.py, ../combat/monsters/a.py and"
            " tests/combat/monsters/test_a.py.\n",
        },
    )
    result = run_step(root, {"moves": {"combat/monsters": "content/monsters"}})
    assert result.returncode == 0, result.stdout + result.stderr
    assert read(root, "notes.md") == (
        "See content/monsters/a.py, ../content/monsters/a.py and"
        " tests/combat/monsters/test_a.py.\n"
    )


def test_merged_modules_become_one_without_importing_themselves(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "features/__init__.py": "",
            "features/valor_features.py": (
                '"""The College of Valor\'s features."""\n\n'
                "from base import Feature\n\n\n"
                "class CombatInspiration(Feature):\n    pass\n"
            ),
            "levels/__init__.py": "",
            "levels/valor.py": (
                '"""The College of Valor\'s levels."""\n\n'
                "from base import Feature\n"
                "from features import valor_features\n"
                "from features.valor_features import CombatInspiration\n\n\n"
                "def level_3():\n"
                "    return [valor_features.CombatInspiration(), CombatInspiration()]\n"
            ),
            "base.py": "class Feature:\n    pass\n",
            "build.py": (
                "from levels.valor import level_3\n"
                "from features.valor_features import CombatInspiration\n"
            ),
        },
    )
    step = {
        "moves": {
            "features/valor_features.py": "classes/bard/valor.py",
            "levels/valor.py": "classes/bard/valor.py",
        }
    }
    result = run_step(root, step)
    assert result.returncode == 0, result.stdout + result.stderr

    merged = read(root, "classes/bard/valor.py")
    assert merged.count("from base import Feature") == 1
    assert "valor_features" not in merged
    assert "return [CombatInspiration(), CombatInspiration()]" in merged
    assert merged.index("class CombatInspiration") < merged.index("def level_3")
    assert "The College of Valor's features." in merged
    assert "The College of Valor's levels." in merged
    build = read(root, "build.py")
    # One import line per module: the two moved modules' imports merge.
    assert build == "from classes.bard.valor import level_3, CombatInspiration\n"
    for folder in ("classes", "classes/bard"):
        (root / folder / "__init__.py").write_text("")
    imports_cleanly(root, "build")


def test_a_name_defined_in_two_merged_modules_stops_the_run(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {"a.py": "X = 1\n", "b.py": "X = 2\n"},
    )
    result = run_step(root, {"moves": {"a.py": "c.py", "b.py": "c.py"}})
    assert result.returncode == 1
    assert "`X` is defined in a.py and b.py" in result.stdout
    assert (root / "a.py").exists()


def test_moved_names_take_their_code_and_imports_along(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "core/__init__.py": "",
            "core/definitions.py": (
                "from enum import Enum\n\n\n"
                "# The six abilities.\n"
                "class Ability(Enum):\n    STR = 'Strength'\n\n\n"
                "class Skill(Enum):\n    ATHLETICS = 'Athletics'\n\n\n"
                "SKILL_ABILITY = {Skill.ATHLETICS: Ability.STR}\n"
            ),
            "user.py": (
                "import core.definitions as Definitions\n"
                "from core.definitions import Ability, Skill\n\n"
                "A = Definitions.Ability.STR\n"
                "B = Definitions.SKILL_ABILITY[Skill.ATHLETICS]\n"
                "C = Ability.STR\n"
            ),
        },
    )
    step = {"names": {"core/definitions.py": {"Ability": "rules/abilities.py"}}}
    result = run_step(root, step)
    assert result.returncode == 0, result.stdout + result.stderr

    abilities = read(root, "rules/abilities.py")
    assert "from enum import Enum" in abilities
    assert "# The six abilities.\nclass Ability(Enum):" in abilities
    definitions = read(root, "core/definitions.py")
    assert "class Ability" not in definitions
    assert "from rules.abilities import Ability" in definitions
    user = read(root, "user.py")
    assert "from rules.abilities import Ability" in user
    assert "from core.definitions import Skill" in user
    assert "A = Ability.STR" in user
    assert "B = Definitions.SKILL_ABILITY[Skill.ATHLETICS]" in user
    (root / "rules" / "__init__.py").write_text("")
    imports_cleanly(root, "user")


def test_a_module_left_empty_by_its_moved_names_is_removed(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "defs.py": "A = 1\nB = 2\n",
            "user.py": "import defs as D\n\nX = D.A + D.B\n",
        },
    )
    step = {"names": {"defs.py": {"A": "one.py", "B": "two.py"}}}
    result = run_step(root, step)
    assert result.returncode == 0, result.stdout + result.stderr

    assert not (root / "defs.py").exists()
    user = read(root, "user.py")
    assert "import defs" not in user
    assert "from one import A" in user and "from two import B" in user
    assert "X = A + B" in user
    imports_cleanly(root, "user")


def test_a_module_emptied_inside_a_moving_folder_is_removed_not_moved(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "core/__init__.py": "",
            "core/defs.py": "A = 1\n",
            "user.py": "from core.defs import A\n\nX = A\n",
            "notes.md": "See core/defs.py.\n",
        },
    )
    step = {"moves": {"core": "rules"}, "names": {"core/defs.py": {"A": "rules/a.py"}}}
    result = run_step(root, step)
    assert result.returncode == 0, result.stdout + result.stderr

    assert not (root / "core").exists()
    assert not (root / "rules" / "defs.py").exists()
    assert read(root, "user.py").startswith("from rules.a import A\n")
    # A removed module has no new path: its mention is left for a person, and listed.
    assert read(root, "notes.md") == "See core/defs.py.\n"
    assert "notes.md:1" in result.stdout
    imports_cleanly(root, "user")


def test_a_move_that_makes_an_import_cycle_stops_the_run(tmp_path):
    root = make_repo(
        tmp_path / "repo",
        {
            "a.py": "import x\n\nA = 1\n",
            "x.py": "import b\n\nX = 1\n",
            "b.py": "B = 1\n",
        },
    )
    result = run_step(root, {"moves": {"a.py": "ab.py", "b.py": "ab.py"}})
    assert result.returncode == 1
    assert "New import cycles" in result.stdout
    assert "ab <-> x" in result.stdout


def test_a_package_init_keeps_importing_its_own_submodules(tmp_path):
    """`from . import a` in a package's __init__ binds the submodule, not a re-export:
    a step that moves something else leaves it alone."""
    init = "from . import a\nfrom .a import X\n"
    root = make_repo(
        tmp_path / "repo",
        {
            "p/__init__.py": init,
            "p/a.py": "X = 1\n",
            "q.py": "Q = 1\n",
            "r.py": "from q import Q\n",
        },
    )
    result = run_step(root, {"moves": {"q.py": "s.py"}})
    assert result.returncode == 0, result.stdout + result.stderr
    assert read(root, "p/__init__.py") == init


def test_dry_run_changes_nothing(tmp_path):
    root = make_repo(
        tmp_path / "repo", {"a.py": "A = 1\n", "b.py": "from a import A\n"}
    )
    result = run_step(root, {"moves": {"a.py": "c.py"}}, "--dry-run", "--diff")
    assert result.returncode == 0, result.stderr
    assert "Dry run: nothing changed." in result.stdout
    assert "+from c import A" in result.stdout
    assert (root / "a.py").exists() and not (root / "c.py").exists()


@pytest.mark.parametrize("step", ["missing"])
def test_an_unknown_step_is_refused(tmp_path, step):
    root = make_repo(tmp_path / "repo", {"a.py": ""})
    map_file = tmp_path / "map.json"
    map_file.write_text(json.dumps({"steps": {}, "done": []}))
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), "--map", str(map_file)]
        + ["apply", "--step", step],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "No step 'missing'" in result.stderr
