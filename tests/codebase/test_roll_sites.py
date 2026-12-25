"""Every place the combat UI rolls dice, with how that roll is made at the
table instead (Notes/active/combat-effects-plan/, design principle 13, step 8.7).

The test finds every call of a dice-rolling function in combat/ui/
and combat/lasting_effects/ by the function it's in, and compares them with ROLL_SITES.
A new place that rolls fails here until it's listed, with its way to the
table; one that no longer rolls fails until its entry goes. Don't add an
entry without the way to the table: build that first (or say in the plan why
there is none, as for the free d20 roller)."""

import ast
from tests._paths import REPO_ROOT

ROOT = REPO_ROOT
FOLDERS = ("combat/ui", "combat/lasting_effects", "combat/fight")

# The functions that roll dice, or roll them for their caller.
ROLLERS = {
    "randint",
    "rolled_damage",
    "roll_bonuses",
    "_roll_d20",
    "roll_save",
    "roll_effect_save",
    "roll_repeat_save",
    "roll_planned_attack",
    "roll_extra_damage",
    "rolled_modifiers",
    "_recharge_roll",
    "_roll_into_turn_order",
    "roll_initiative",
    "roll",  # Dice.roll
}

# (file, function, what it calls): how the roll is made at the table. A
# helper's entry says so; its callers carry the way to the table.
ROLL_SITES: dict[tuple[str, str, str], str] = {
    # The helpers
    ("saves.py", "_roll_d20", "randint"): "helper",
    ("modifiers.py", "rolled_modifiers", "roll"): "helper",
    ("saves.py", "roll_bonuses", "roll"): "helper",
    ("saves.py", "roll_save", "randint"): "helper: typed= is the table's",
    ("saves.py", "roll_save", "_roll_d20"): "helper: typed= is the table's",
    ("saves.py", "roll_save", "roll_bonuses"): "helper: typed= is the table's",
    ("saves.py", "roll_effect_save", "roll_save"): "helper: typed= is the table's",
    ("saves.py", "roll_repeat_save", "roll_save"): "helper: typed= is the table's",
    ("saves.py", "roll_planned_attack", "_roll_d20"): "helper",
    ("saves.py", "roll_planned_attack", "roll_bonuses"): "helper",
    ("saves.py", "roll_extra_damage", "roll"): "helper: plan.at_table",
    ("saves.py", "rolled_damage", "roll"): "helper",
    ("saves.py", "read_damage", "rolled_damage"): "the Damage field: a total",
    ("saves.py", "read_hit_points", "rolled_damage"): "the Damage field: a total",
    ("turn_start.py", "_recharge_roll", "randint"): "helper",
    # The Custom Effect dialog
    ("use_cast/texts.py", "damage_preview", "rolled_damage"): "a preview only",
    ("use_cast/dialog.py", "show_typed_type", "rolled_damage"): "a preview only",
    ("apply.py", "_roll_attack", "roll_planned_attack"): (
        "a box per target (typedAttack)"
    ),
    ("effects_given.py", "with_hit_extras", "roll_extra_damage"): (
        "a box under the target's row (typedExtra, 8.1)"
    ),
    ("effect_saves.py", "save_against_effect", "roll_effect_save"): (
        "a box per target (typedTotal)"
    ),
    ("effects_given.py", "give_badge_modifiers", "rolled_modifiers"): (
        "the dialog's Hit Point maximum box (8.6)"
    ),
    # Turns
    ("repeat_saves.py", "roll_repeat", "roll_repeat_save"): (
        "a player's is a reminder; a monster's with monsters_roll_turn_dice off"
    ),
    ("turn_start.py", "start_monster_turn", "_recharge_roll"): (
        "monsters_roll_turn_dice off: a reminder, and ↺"
    ),
    ("turn_triggers.py", "_give_hit_points", "roll"): (
        "dice from a player's badge, or with monsters_roll_turn_dice off: a"
        " turn-column button opening the dialog (8.6)"
    ),
    ("concentration_saves.py", "roll_concentration", "roll_save"): (
        "monsters_roll_concentration off (the default), and a player's always"
        " (players_roll_concentration is the simulator's alone): on the card"
    ),
    ("death_saves.py", "roll_death_save", "randint"): (
        "the card's Fail, Nat 1, Nat 20 and Save buttons (the window never rolls it)"
    ),
    # The main window
    ("turn_panel_mixin.py", "_roll_action", "_roll_d20"): (
        "the Attack roll field, typed instead of pressing the button"
    ),
    ("turn_panel_mixin.py", "_roll_action", "roll_bonuses"): (
        "the Attack roll field, typed instead of pressing the button"
    ),
    ("turn_panel_mixin.py", "_roll_action", "roll"): (
        "the Damage field it fills, changed before Enter"
    ),
    ("turn_panel_mixin.py", "_roll_action", "roll_extra_damage"): (
        "the Damage field it fills, changed before Enter"
    ),
    ("attacks.py", "answered_reduction", "roll"): (
        "the trigger pop-up's box (triggerRolled, 8.2)"
    ),
    ("trigger_answers.py", "reroll_failed_save", "roll_effect_save"): (
        "the trigger pop-up's box (triggerRolled, 6.7): the new total"
    ),
    # Initiative
    ("fight.py", "roll_initiative", "randint"): "helper",
    ("turns_mixin.py", "_add_initiative_row._roll", "roll_initiative"): (
        "the row's box"
    ),
    ("turns_mixin.py", "_roll_initiative", "roll_initiative"): "the row's box",
    ("summons.py", "_roll_into_turn_order", "roll_initiative"): "helper",
    ("summons.py", "_join_fight", "_roll_into_turn_order"): (
        "the card's Set initiative... (8.4)"
    ),
    # Not a rules roll: the free d20 under the turn panel.
    ("rolls_mixin.py", "_roll_d20", "randint"): "not a rules roll",
}


def _roll_calls() -> set[tuple[str, str, str]]:
    found = set()
    for folder in FOLDERS:
        # Subfolders too (use_cast/), keyed by their path in the folder.
        for path in sorted((ROOT / folder).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            found |= _calls_in(tree, path.relative_to(ROOT / folder).as_posix())
    return found


def _calls_in(tree: ast.AST, file: str) -> set[tuple[str, str, str]]:
    found: set[tuple[str, str, str]] = set()
    stack: list[str] = []

    class Visitor(ast.NodeVisitor):
        def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef):
            stack.append(node.name)
            self.generic_visit(node)
            stack.pop()

        def visit_FunctionDef(self, node: ast.FunctionDef):
            self._visit_function(node)

        def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
            self._visit_function(node)

        def visit_Call(self, node):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else None
            if isinstance(func, ast.Name):
                name = func.id
            if name in ROLLERS:
                found.add((file, ".".join(stack), name))
            self.generic_visit(node)

    Visitor().visit(tree)
    return found


def test_every_roll_has_a_way_to_be_made_at_the_table():
    found = _roll_calls()
    new = sorted(found - ROLL_SITES.keys())
    assert not new, (
        "These roll dice but aren't in ROLL_SITES. Give each a way to type"
        f" the roll in (plan principle 13), then list it: {new}"
    )


def test_every_listed_roll_still_rolls():
    gone = sorted(ROLL_SITES.keys() - _roll_calls())
    assert not gone, f"These no longer roll; take them out of ROLL_SITES: {gone}"


def test_every_roll_sites_file_is_in_one_folder():
    # Keys are paths within a scanned folder, so a file that rolls (or is
    # listed) mustn't share its path with a file in another folder: when
    # combat/fight and combat/ui both had a resources.py (R31), a
    # roll added to one could pass as the other's listed roll.
    homes: dict[str, list[str]] = {}
    for folder in FOLDERS:
        for path in (ROOT / folder).rglob("*.py"):
            homes.setdefault(path.relative_to(ROOT / folder).as_posix(), []).append(
                folder
            )
    files = {file for file, _, _ in _roll_calls() | ROLL_SITES.keys()}
    shared = {file: homes[file] for file in files if len(homes.get(file, [])) > 1}
    assert not shared, f"Roll sites whose file is in several folders: {shared}"


def test_every_entry_says_how():
    assert all(how.strip() for how in ROLL_SITES.values())
