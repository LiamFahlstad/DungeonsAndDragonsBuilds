"""Is this monster done? Every check the balance-monster workflow needs, in one call.

Usage (from the repo root):
    python .claude/skills/balance-monster/check_monster.py "Accursed"
    python .claude/skills/balance-monster/check_monster.py "Accursed" "Fresh Accursed"   # batch
    python .claude/skills/balance-monster/check_monster.py --all-homebrew               # every homebrew monster

For each monster:
  score       monster_score.py's `score`; FAIL outside 0.40-0.60
  implied CR  monster_cr_compare.py's implied CR and its distance from cr=; CHECK beyond 1 CR
  outliers    the three scored attributes furthest from the CR tier's mean (what to tune first)
  abilities   homebrew only: traits + actions + bonus actions + reactions, leaving out the species traits
              its species= gives; FAIL above 4, CHECK with no trait of its own
  fields      homebrew only: super().__init__ keywords in the template's order; WARN on a deviation
Exit code 1 when any monster FAILs, so a clean run is the definition of "done".

The numbers come from combat/tools (the same code as monster_score.py and monster_cr_compare.py),
so this never disagrees with them. Use `monster_score.py -v` for the full per-attribute breakdown.
"""

import argparse
import ast
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from engine.creatures.monster_abilities import (
    MonsterAbility,
    SpeciesTrait,
)  # noqa: E402
from combat.tools.monster_stats import (  # noqa: E402
    Match,
    build_continuous_stats,
    build_stats,
    cr_key,
    extract_all,
    find_matches,
    implied_cr,
    score_monster,
    stat_block_classes,
)

BAND = (0.40, 0.60)
MAX_ABILITIES = 4
CR_TOLERANCE = 1.0
from combat.tools.generate_monsters import FIELDS_AFTER  # noqa: E402
from content.monsters.catalog import cr_folders, tier_module_name  # noqa: E402

# The order generate_monsters.py emits, plus the optional homebrew-only `description`, which every
# homebrew monster that has one places right after `combatant_type`, and `species` (a dwarf or orc
# NPC), right after `monster_type_note`. The fields read from the
# speed and senses text (FIELDS_AFTER: speed_swim_ft, darkvision_ft, spell_save_dc, ...) come
# right after their text's line, only the ones it gives.
OPTIONAL_FIELDS = {
    "description",
    "species",
    *(n for names in FIELDS_AFTER.values() for n in names),
}
FIELD_ORDER = [
    "combatant_type",
    "description",
    "hp",
    "ac",
    "temp_hp",
    "conditions",
    "ability_scores",
    "saving_throws",
    "spell_slots",
    "cr",
    "monster_type",
    "monster_type_note",
    "species",
    "alignment",
    "size",
    "ac_note",
    "hp_formula",
    "speed_ground_ft",
    "speed_fly_ft",
    "speed_climb_ft",
    "speed_special_rules",
    *FIELDS_AFTER["speed_special_rules"],
    "skills",
    "damage_vulnerabilities",
    "damage_resistances",
    "damage_immunities",
    "condition_immunities",
    "senses",
    *FIELDS_AFTER["senses"],
    "languages",
    "traits",
    "actions",
    "bonus_actions",
    "reactions",
    "legendary_actions",
    "legendary_resistances",
    "lair_actions",
    "mythic_actions",
]


def homebrew_classes() -> dict[str, tuple[type, Path]]:
    """combatant_type -> (class, file) for every monsters_homebrew.py class."""
    found = {}
    for folder in cr_folders():
        path = folder / "monsters_homebrew.py"
        if not path.exists():
            continue
        module = importlib.import_module(tier_module_name(folder, path.stem))
        for cls in stat_block_classes(module):
            found[cls().combatant_type] = (
                cls,
                path,
            )  # pyright: ignore[reportCallIssue]
    return found


def init_keywords(cls: type, path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == cls.__name__:
            for call in ast.walk(node):
                if (
                    isinstance(call, ast.Call)
                    and isinstance(call.func, ast.Attribute)
                    and call.func.attr == "__init__"
                ):
                    return [k.arg for k in call.keywords if k.arg]
    return []


def own_abilities(abilities: list[MonsterAbility] | None) -> list[MonsterAbility]:
    """The abilities the stat block writes itself: not the species traits its species= adds, which
    the house rule's count leaves out."""
    return [a for a in abilities or [] if not isinstance(a, SpeciesTrait)]


def field_problems(keywords: list[str]) -> list[str]:
    problems = []
    unknown = [k for k in keywords if k not in FIELD_ORDER]
    missing = [k for k in FIELD_ORDER if k not in keywords and k not in OPTIONAL_FIELDS]
    if unknown:
        problems.append("unexpected " + ", ".join(unknown))
    if missing:
        problems.append("missing " + ", ".join(missing))
    known = [k for k in keywords if k in FIELD_ORDER]
    if known != sorted(known, key=FIELD_ORDER.index):
        first = next(
            a for a, b in zip(known, sorted(known, key=FIELD_ORDER.index)) if a != b
        )
        problems.append(f"out of order from {first!r}")
    return problems


def check(m, is_homebrew, stats, attr_tiers, cr_nums, classes) -> bool:
    result = score_monster(m, stats)
    score, k = result.scores["score"], result.scored_count
    lines, failed = [], False

    in_band = BAND[0] <= score <= BAND[1]
    # Official monsters are reference data, not ours to rebalance: report, never fail.
    failed |= is_homebrew and not in_band
    outcome = "FAIL" if is_homebrew else "info"
    verdict = (
        "OK" if in_band else f"{outcome} too {'strong' if score > BAND[1] else 'weak'}"
    )
    lines.append(
        f"  score       {score:.2f}   {verdict} (target {BAND[0]:.2f}-{BAND[1]:.2f}, {k} scored attrs)"
    )

    implied = implied_cr(m, attr_tiers, cr_nums)
    if implied.value is None:
        lines.append("  implied CR  n/a")
    else:
        delta = implied.value - cr_key(m.cr)
        note = "OK" if abs(delta) <= CR_TOLERANCE else "CHECK cr= looks off"
        lines.append(f"  implied CR  {implied.text}   delta {delta:+.2f}  {note}")

    # dmg/dpr are shown by monster_score.py but never scored, so they are never "what to tune".
    scored = [
        (r.attribute.label, r.z)
        for r in result.readings
        if r.z is not None and r.attribute.scored
    ]
    top = sorted(scored, key=lambda item: abs(item[1]), reverse=True)[:3]
    lines.append("  outliers    " + ", ".join(f"{label} {z:+.1f}" for label, z in top))

    if is_homebrew and m.name in classes:
        cls, path = classes[m.name]
        instance = cls()  # pyright: ignore[reportCallIssue]
        traits = len(own_abilities(instance.traits))
        total = traits + sum(
            len(own_abilities(section))
            for section in (
                instance.actions,
                instance.bonus_actions,
                instance.reactions,
            )
        )
        if total > MAX_ABILITIES:
            failed = True
            note = f"FAIL house rule is at most {MAX_ABILITIES}"
        else:
            note = "OK" if traits else "CHECK prefer at least one trait"
        lines.append(
            f"  abilities   {total}/{MAX_ABILITIES}    {note} ({traits} trait{'s' if traits != 1 else ''})"
        )
        problems = field_problems(init_keywords(cls, path))
        lines.append(
            "  fields      " + ("OK" if not problems else "WARN " + "; ".join(problems))
        )
        where = f"{path.relative_to(ROOT).as_posix()}:{cls.__name__}"
    else:
        where = "official" if not is_homebrew else "homebrew (class not found)"

    print(f"{m.name}  (CR {m.cr}, {where})")
    print("\n".join(lines))
    result = "FAIL" if failed else ("PASS" if is_homebrew else "n/a (official monster)")
    print(f"  RESULT      {result}\n")
    return not failed


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "names", nargs="*", help='exact combatant_type, e.g. "Accursed"'
    )
    parser.add_argument(
        "--all-homebrew", action="store_true", help="check every homebrew monster"
    )
    args = parser.parse_args()
    if not args.names and not args.all_homebrew:
        parser.error("give monster names or --all-homebrew")

    data, errors = extract_all()
    for error in errors:
        print(f"warning: {error}", file=sys.stderr)
    stats = build_stats(data.monsters)
    attr_tiers = build_continuous_stats(data.monsters)
    cr_nums = sorted({cr_key(cr) for cr in data.cr_order})
    classes = homebrew_classes()

    targets, ok = [], True
    if args.all_homebrew:
        targets = [Match(m, True) for m in data.homebrew]
    for name in args.names:
        matches = find_matches(name, data.monsters, data.homebrew)
        if len(matches) != 1:
            listed = ", ".join(match.monster.name for match in matches[:8]) or "none"
            print(
                f'"{name}": {len(matches)} matches ({listed}); use the exact combatant_type\n'
            )
            ok = False
            continue
        targets.append(matches[0])

    results = [
        check(t.monster, t.homebrew, stats, attr_tiers, cr_nums, classes)
        for t in targets
    ]
    if len(results) > 1:
        print(f"{sum(results)}/{len(results)} PASS")
    return 0 if ok and all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
