"""Every attribute probe with a literal name - `getattr(x, "name", ...)` and
`hasattr(x, "name")` - in the code that runs as the app does (Combat/
outside Combat/Tools/, Model/, Presentation/, CharacterContent/, Core/,
Utils/, Builds/), with why it's there (Notes/getattr-cleanup-plan.md, guard
test G).

A probe hides the attribute's name in a string: a rename makes it return its
default instead of failing, and neither pyright nor the IDE's rename sees it.
An attribute every object of the type has is declared on the type and read
plainly; one only some have is checked with `isinstance`; a value with two
shapes gets one where it enters. The test finds every probe by the dotted
function or class it's in and the name it probes, and compares them with
PROBES. A new one fails here until it's listed; one that's gone fails until
its entry goes.

Each entry says why it's there:
- "stays: <why>": reflection that's generic by design (an AST node, a class
  found by discovery);
- "phase N": a probe that phase of the plan removes.

Don't add a "phase" entry for new code: declare the attribute, annotate the
parameter, or convert the value where it enters instead. A computed name
(`getattr(self, field.name)` over `attr.fields`) isn't a probe and isn't
listed."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = (
    "Combat",
    "Model",
    "Presentation",
    "CharacterContent",
    "Core",
    "Utils",
    "Builds",
)
# Authoring tools and scrapers run by hand, on third-party objects.
SKIPPED = ("Combat/Tools/",)

KINDS = ("stays: ", "phase ")

# (file, dotted scope, probed name): why it's there.
PROBES: dict[tuple[str, str, str], str] = {
    # Phase 1 leftovers: a sheet or not (1.6), the status label (Q6), the
    # unarmed strike (Q5).
    ("Combat/Arena/senses.py", "sense_ranges", "senses"): "phase 1",
    (
        "Combat/CombatUIQt/window_mixin.py",
        "WindowMixin._clear_status",
        "_status_label",
    ): ("phase 1"),
    (
        "CharacterContent/Features/CharacterFeats/GeneralFeats.py",
        "Grappler.combat_effects",
        "weapons",
    ): "phase 1",
    (
        "CharacterContent/Features/CharacterFeats/GeneralFeats.py",
        "Grappler.combat_effects",
        "is_unarmed_strike",
    ): "phase 1",
    # Phase 3: an enum or its text.
    ("Combat/CombatUIQt/cards_mixin.py", "_add_defenses", "value"): "phase 3",
    ("Combat/CombatUIQt/dialogs_mixin.py", "_display", "value"): "phase 3",
    ("Combat/Fight/damage.py", "_damage_type_value", "value"): "phase 3",
    ("Combat/Fight/gates.py", "creature_type_of", "value"): "phase 3",
    ("Combat/Fight/saves.py", "is_immune_to", "value"): "phase 3",
    ("Combat/PlayerCombatant.py", "combatant_from_character", "value"): "phase 3",
    ("Combat/WildShape.py", "can_cast_in_form", "value"): "phase 3",
    ("Model/Content/CombatGates.py", "_gate_to_dict", "value"): "phase 3",
    ("Presentation/CreatureStatBlocks.py", "_display", "value"): "phase 3",
    (
        "CharacterContent/Features/CharacterFeats/GeneralFeats.py",
        "FeyTouched.combat_effects",
        "value",
    ): "phase 3",
    (
        "CharacterContent/Features/CharacterFeats/OriginFeats.py",
        "MagicInitiate.combat_effects",
        "value",
    ): "phase 3",
    # Phase 4: a stat-block ability, or the dict it becomes in a saved log.
    ("Combat/Arena/speeds.py", "_trait_names", "name"): "phase 4",
    ("Combat/CombatUIQt/arena_mixin.py", "_has_trait", "name"): "phase 4",
    ("Combat/Effects/always_on.py", "_trait_names", "name"): "phase 4",
    ("Combat/Fight/auras.py", "has_pack_tactics", "name"): "phase 4",
    ("Combat/Fight/damage.py", "_entry_damage_types", "damage_types"): "phase 4",
    ("Combat/Fight/monster_actions.py", "ability_effects", "combat_effects"): (
        "phase 4"
    ),
    ("Combat/Fight/summons.py", "_ability_name", "name"): "phase 4",
    (
        "Model/Creatures/MonsterAbilities.py",
        "stated_reach_and_range",
        "combat_effects",
    ): ("phase 4"),
    ("Model/Creatures/MonsterStatText.py", "_description", "description"): "phase 4",
    # Phase 5: the Character Creator's descriptions, one function for every
    # kind of content.
    ("Builds/CharacterCreator/Ui.py", "_describe_instance", "get_description"): (
        "phase 5"
    ),
    ("Builds/CharacterCreator/Ui.py", "_describe_instance", "description"): "phase 5",
    ("Builds/CharacterCreator/Ui.py", "_describe_instance", "description_text"): (
        "phase 5"
    ),
    ("Builds/CharacterCreator/Ui.py", "_describe_instance", "stats"): "phase 5",
    ("Builds/CharacterCreator/Ui.py", "_describe_instance", "properties"): "phase 5",
    ("Builds/CharacterCreator/Ui.py", "_describe_instance", "mastery"): "phase 5",
    # Generic by design.
    (
        "CharacterContent/Spells/SpellClassConverter.py",
        "with_class_member",
        "decorator_list",
    ): ("stays: an AST node of any kind; only some have decorators"),
    ("Builds/CharacterCreator/Ui.py", "EnumEditor.__init__", "__module__"): (
        "stays: classes found by discovery, read by the module they're in"
    ),
}


def _probes_in(tree: ast.AST) -> set[tuple[str, str]]:
    """(dotted class/function scope, name) of each literal-name getattr or
    hasattr call."""
    found: set[tuple[str, str]] = set()
    stack: list[str] = []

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

        def visit_Call(self, node: ast.Call):
            func = node.func
            if (
                isinstance(func, ast.Name)
                and func.id in ("getattr", "hasattr")
                and len(node.args) >= 2
                and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, str)
            ):
                found.add((".".join(stack) or "<module>", node.args[1].value))
            self.generic_visit(node)

    Visitor().visit(tree)
    return found


def _probes() -> set[tuple[str, str, str]]:
    found = set()
    for folder in FOLDERS:
        for path in sorted((ROOT / folder).rglob("*.py")):
            file = path.relative_to(ROOT).as_posix()
            if file.startswith(SKIPPED):
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            found |= {(file, scope, name) for scope, name in _probes_in(tree)}
    return found


def test_every_probe_is_listed():
    new = sorted(_probes() - PROBES.keys())
    assert not new, (
        "These probe an attribute by a literal name but aren't in PROBES."
        " Declare the attribute on its type, annotate the parameter, or"
        " convert the value where it enters (Notes/getattr-cleanup-plan.md);"
        f" list it only if it's generic by design: {new}"
    )


def test_every_listed_probe_is_still_there():
    gone = sorted(PROBES.keys() - _probes())
    assert not gone, f"These no longer probe; take them out of PROBES: {gone}"


def test_every_entry_says_why():
    bad = {key: kind for key, kind in PROBES.items() if not kind.startswith(KINDS)}
    assert not bad, f"Each entry starts with one of {KINDS}: {bad}"
