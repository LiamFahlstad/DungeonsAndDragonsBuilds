"""Where usage_tags are, whether they're valid, and how similar things were tagged.

Usage (from the repo root):
    python .claude/skills/usage-tags/tag_report.py check                 # validate every tag (exit 1 on a problem)
    python .claude/skills/usage-tags/tag_report.py file <path.py> ...     # each feature in these files and its tags
    python .claude/skills/usage-tags/tag_report.py with buff control      # features/spells tagged with all of these
    python .claude/skills/usage-tags/tag_report.py spells --untagged [--level N] [--class Wizard]
                                                                         # spells that render untagged, and the file to tag them in
    python .claude/skills/usage-tags/tag_report.py set-spell "Fireball" damage   # says where to write a spell's tags

Features carry usage_tags=[...] in their __init__ call (found here by parsing the code, not
importing it). Every spell is a class (content/spells/spell_classes) and carries them in
its SpellRules(usage_tags=...). A spell scraped since, a record with no class yet, has none: convert
it first (python -m content.spells.spell_class_converter --name "<spell>"), then tag its
class. This tool resolves the same choice as SpellFactory, so "untagged" means "renders with no
chips".
"""

import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TAGS = ("heal", "buff", "control", "damage", "utility", "summon")
FEATURE_DIR = ROOT / "content"
SPELL_DIR = ROOT / "content" / "spells"
# SpellFactory.json_paths, highest priority first: the first source holding a spell wins.
SPELL_SOURCES = ("spells_dnd2024", "spells_aidedd", "spells_dnd5e")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


# Class-body attributes a base class's __init__ may pass on as usage_tags=self._USAGE_TAGS.
# (Not plain `usage_tags`: that's an attrs field such as SpellRules', and spell classes pass
# tuples to SpellRules, which is why the keyword below counts only list literals.)
TAG_ATTRIBUTES = ("_USAGE_TAGS", "USAGE_TAGS")


def _literal_tags(node: ast.expr, kinds=(ast.List,)) -> list | None:
    if not isinstance(node, kinds):
        return None
    return [
        e.value if isinstance(e, ast.Constant) else ast.unparse(e) for e in node.elts
    ]


def _class_attribute_tags(cls: ast.ClassDef) -> tuple[list, int] | None:
    """A literal `_USAGE_TAGS = [...]` (or annotated) set directly in the class body."""
    for stmt in cls.body:
        if isinstance(stmt, ast.Assign):
            names = [t.id for t in stmt.targets if isinstance(t, ast.Name)]
        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
            names = [stmt.target.id]
        else:
            continue
        if stmt.value is not None and any(n in TAG_ATTRIBUTES for n in names):
            tags = _literal_tags(stmt.value, (ast.List, ast.Tuple))
            if tags is not None:
                return tags, stmt.value.lineno
    return None


def feature_tags(paths=None) -> list[dict]:
    """Every class whose own __init__ call passes a literal usage_tags list (or whose body sets
    a literal _USAGE_TAGS for a base class to pass on), plus untagged classes in explicitly
    requested files (so `file` can show what's missing)."""
    files = paths or sorted(FEATURE_DIR.rglob("*.py"))
    found = []
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
            tags, line = None, cls.lineno
            for call in ast.walk(cls):
                if not isinstance(call, ast.Call):
                    continue
                kw = next((k for k in call.keywords if k.arg == "usage_tags"), None)
                if kw is not None and _literal_tags(kw.value) is not None:
                    tags = _literal_tags(kw.value)
                    line = kw.value.lineno
                    break
            if tags is None and (attribute := _class_attribute_tags(cls)) is not None:
                tags, line = attribute
            if tags is not None or paths:
                found.append(
                    {"name": cls.name, "where": f"{rel(path)}:{line}", "tags": tags}
                )
    return found


def class_spell_tags() -> list[dict]:
    """Spells written as classes (content/spells/spell_classes), which SpellFactory uses
    instead of any JSON record of the same name: their tags are SpellRules.usage_tags.
    """
    import inspect

    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from content.spells.spell_factory import ClassSpell

    spells = []
    for cls in ClassSpell.all_classes():
        name = cls.rules.name
        lines, start = inspect.getsourcelines(cls)
        offset = next((i for i, text in enumerate(lines) if "usage_tags" in text), 0)
        spells.append(
            {
                "name": name,
                "where": f"{rel(Path(inspect.getsourcefile(cls)))}:{start + offset}",
                "tags": list(cls.rules.usage_tags) or None,
                "level": cls.rules.level,
                "classes": [getattr(c, "value", c) for c in cls.rules.classes],
                "shadowed_source_tags": False,
                "is_class": True,
            }
        )
    return spells


def spell_tags() -> list[dict]:
    """The spell SpellFactory renders for each name (its class, else the winning JSON record),
    with its tags and where they live. A record has no tags: SpellFactory reads only the
    rules from it, so a spell without a class is listed untagged, to convert first."""
    spells = class_spell_tags()
    seen = {spell["name"] for spell in spells}
    for source in SPELL_SOURCES:
        path = SPELL_DIR / f"{source}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for name, record in data.items():
            if name in seen:
                continue  # a higher-priority source already supplies this spell
            seen.add(name)
            spells.append(
                {
                    "name": name,
                    "where": f"{rel(path)} (no class yet: convert it first)",
                    "tags": record.get("usage_tags"),
                    "level": record.get("level"),
                    "classes": record.get("classes") or [],
                    "shadowed_source_tags": "usage_tags" in record,
                }
            )
    return spells


def problems_in(items: list[dict], kind: str) -> list[str]:
    problems = []
    for item in items:
        tags = item["tags"]
        if tags is None:
            continue
        label = f"{kind} {item['name']} ({item['where']})"
        if not tags:
            problems.append(f"{label}: empty list; omit usage_tags instead")
        bad = [t for t in tags if t not in TAGS]
        if bad:
            problems.append(
                f"{label}: unknown tag(s) {bad}; allowed: {', '.join(TAGS)}"
            )
        if len(set(tags)) != len(tags):
            problems.append(f"{label}: duplicate tag in {tags}")
        if item.get("shadowed_source_tags"):
            problems.append(
                f"{label}: usage_tags in a scraped record are never read; convert the spell"
                " and tag its class"
            )
    return problems


def cmd_check(_args) -> int:
    features, spells = feature_tags(), spell_tags()
    problems = problems_in(features, "feature") + problems_in(spells, "spell")
    for kind, items in (("features", features), ("spells", spells)):
        tagged = [i for i in items if i["tags"]]
        counts = {t: sum(t in i["tags"] for i in tagged) for t in TAGS}
        print(
            f"{kind}: {len(tagged)} tagged"
            + (f" of {len(items)}" if kind == "spells" else "")
            + "  ("
            + ", ".join(f"{t} {n}" for t, n in counts.items())
            + ")"
        )
    for problem in problems:
        print(f"  PROBLEM  {problem}")
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def cmd_file(args) -> int:
    paths = [Path(p).resolve() for p in args.paths]
    for item in feature_tags(paths):
        tags = ", ".join(item["tags"]) if item["tags"] else "-"
        print(f"  {item['name']:<40} {tags:<28} {item['where']}")
    return 0


def cmd_with(args) -> int:
    wanted = set(args.tags)
    unknown = wanted - set(TAGS)
    if unknown:
        print(f"unknown tag(s) {sorted(unknown)}; allowed: {', '.join(TAGS)}")
        return 1
    for kind, items in (("feature", feature_tags()), ("spell", spell_tags())):
        for item in items:
            if item["tags"] and wanted <= set(item["tags"]):
                print(
                    f"  {kind:<8} {item['name']:<40} {', '.join(item['tags']):<28} {item['where']}"
                )
    return 0


def cmd_set_spell(args) -> int:
    """Every spell's tags are in its class now, written by hand: this says where."""
    bad = [tag for tag in args.tags if tag not in TAGS]
    if bad:
        print(f"unknown tag(s) {bad}; allowed: {', '.join(TAGS)}")
        return 1
    spell = next((s for s in spell_tags() if s["name"] == args.name), None)
    if spell is None:
        print(
            f"no spell named {args.name!r} in {', '.join(SPELL_SOURCES)} or a class (names are case-sensitive)"
        )
        return 1
    if spell.get("is_class"):
        print(
            f"{args.name} is a class spell: edit usage_tags in its SpellRules at {spell['where']}"
        )
    else:
        print(
            f"{args.name} has no class yet: python -m content.spells.spell_class_converter"
            f' --name "{args.name}", then edit usage_tags in its SpellRules'
        )
    return 1


def cmd_spells(args) -> int:
    for spell in spell_tags():
        if args.untagged and spell["tags"]:
            continue
        if args.level is not None and spell["level"] != args.level:
            continue
        if args.cls and args.cls not in spell["classes"]:
            continue
        tags = ", ".join(spell["tags"]) if spell["tags"] else "-"
        print(
            f"  L{spell['level']}  {spell['name']:<36} {tags:<28} tag in {spell['where']}"
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="validate every tag").set_defaults(run=cmd_check)
    file_parser = sub.add_parser(
        "file", help="list each feature class in these files with its tags"
    )
    file_parser.add_argument("paths", nargs="+")
    file_parser.set_defaults(run=cmd_file)
    with_parser = sub.add_parser(
        "with", help="features and spells tagged with all of these tags"
    )
    with_parser.add_argument("tags", nargs="+")
    with_parser.set_defaults(run=cmd_with)
    spells_parser = sub.add_parser("spells", help="spells as rendered, with their tags")
    spells_parser.add_argument("--untagged", action="store_true")
    spells_parser.add_argument("--level", type=int)
    spells_parser.add_argument("--class", dest="cls")
    spells_parser.set_defaults(run=cmd_spells)
    set_parser = sub.add_parser(
        "set-spell", help="say where to write a spell's usage_tags (its class)"
    )
    set_parser.add_argument("name")
    set_parser.add_argument("tags", nargs="*")
    set_parser.add_argument(
        "--clear", action="store_true", help="(where to remove them: the same place)"
    )
    set_parser.set_defaults(run=cmd_set_spell)
    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
