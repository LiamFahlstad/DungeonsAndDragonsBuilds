"""Quick CLI: compare monsters' power level across *different* CR tiers.

monster_score.py's score is always relative to a monster's own CR tier --
a 0.90 at CR 2 and a 0.90 at CR 15 both mean "strong for its own CR," but
say nothing about how those two monsters would actually fare against each
other. This script instead computes each monster's *implied CR*: the
continuous CR value (interpolated between official CR tiers' fitted stat
distributions) at which its raw stats would be exactly average (composite
z-score = 0). It reuses monster_score.py's ATTRS list and scored/invert
choices directly (same fitted means/stds, same excluded DMG/DPR noise), so
the two tools can't drift apart -- this just asks a different question of
the same underlying model.

Comparing implied CR (instead of assigned CR or per-tier score) puts
monsters from different CR tiers on one common scale, and the "delta"
column (implied - assigned) flags monsters that are over- or under-tuned
relative to their label -- e.g. delta +3.5 means "built more like a CR
(assigned + 3.5) monster than what its label says."

Usage (from the repo root):
    python Combat/Tools/monster_cr_compare.py "Air Elemental" "Barbed Devil"
    python Combat/Tools/monster_cr_compare.py -v "Priest of the Black Tongues"
"""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from Combat.Tools.monster_stats import (  # noqa: E402
    SCORED_ATTR_COUNT,
    build_continuous_stats,
    build_stats,
    composite_z,
    cr_key,
    extract_all,
    find_matches,
    ImpliedCr,
    Match,
    MonsterScore,
    implied_cr,
    score_monster,
)


@dataclass(frozen=True)
class _Row:
    """One monster's line in the table."""

    match: Match
    assigned_cr: float
    implied: ImpliedCr
    score: MonsterScore


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "names", nargs="+", help='Monster name(s), e.g. "Air Elemental"'
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="show the composite z-score at every official CR tier",
    )
    args = parser.parse_args()

    data, errors = extract_all()
    for e in errors:
        print(f"warning: {e}", file=sys.stderr)
    stats = build_stats(data.monsters)
    attr_tiers = build_continuous_stats(data.monsters)
    cr_order_nums = sorted({cr_key(cr) for cr in data.cr_order})

    ok = True
    results = []
    for name in args.names:
        matches = find_matches(name, data.monsters, data.homebrew)
        if not matches:
            print(f'"{name}": no monster found')
            ok = False
            continue
        if len(matches) > 1:
            listed = ", ".join(match.monster.name for match in matches[:8])
            more = "..." if len(matches) > 8 else ""
            print(
                f'"{name}": {len(matches)} matches, be more specific -> {listed}{more}'
            )
            ok = False
            continue

        m = matches[0].monster
        results.append(
            _Row(
                matches[0],
                cr_key(m.cr),
                implied_cr(m, attr_tiers, cr_order_nums),
                score_monster(m, stats),
            )
        )

    if results:
        # Sort strongest-implied-CR first so monsters from different tiers
        # line up on the one scale this tool exists to provide.
        results.sort(
            key=lambda row: (
                row.implied.value if row.implied.value is not None else -1
            ),
            reverse=True,
        )

        print(
            f"{'Name':<32} {'CR':<7} {'Implied CR':<12} {'Delta':<8} {'Score':<7} Attrs"
        )
        for row in results:
            m = row.match.monster
            tag = "  [homebrew]" if row.match.homebrew else ""
            implied = row.implied
            delta_str = (
                "n/a"
                if implied.value is None
                else f"{implied.value - row.assigned_cr:+.2f}"
            )
            print(
                f"{m.name:<32} {m.cr:<7} {implied.text:<12} {delta_str:<8} "
                f"{row.score.scores['score']:<7.2f} "
                f"{row.score.scored_count}/{SCORED_ATTR_COUNT}{tag}"
            )
            if args.verbose:
                for cr_num in cr_order_nums:
                    composite = composite_z(m, cr_num, attr_tiers)
                    f = composite.average
                    f_str = f"{f:+.2f}" if f is not None else "n/a"
                    print(
                        f"    CR {cr_num:<6} avg z {f_str:<7} ({composite.count} attrs)"
                    )

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
