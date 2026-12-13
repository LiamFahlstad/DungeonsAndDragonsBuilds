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
    implied_cr,
    score_monster,
)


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
    stats = build_stats(data["monsters"])
    attr_tiers = build_continuous_stats(data["monsters"])
    cr_order_nums = sorted({cr_key(cr) for cr in data["cr_order"]})

    ok = True
    results = []
    for name in args.names:
        matches = find_matches(name, data["monsters"], data["homebrew"])
        if not matches:
            print(f'"{name}": no monster found')
            ok = False
            continue
        if len(matches) > 1:
            listed = ", ".join(m["name"] for m, _ in matches[:8])
            more = "..." if len(matches) > 8 else ""
            print(
                f'"{name}": {len(matches)} matches, be more specific -> {listed}{more}'
            )
            ok = False
            continue

        m, is_homebrew = matches[0]
        assigned_cr_num = cr_key(m["cr"])
        cr_val, clamped = implied_cr(m, attr_tiers, cr_order_nums)
        scores, k, _breakdown = score_monster(m, stats)
        results.append((m, is_homebrew, assigned_cr_num, cr_val, clamped, scores, k))

    if results:
        # Sort strongest-implied-CR first so monsters from different tiers
        # line up on the one scale this tool exists to provide.
        results.sort(key=lambda r: r[3] if r[3] is not None else -1, reverse=True)

        print(
            f"{'Name':<32} {'CR':<7} {'Implied CR':<12} {'Delta':<8} {'Score':<7} Attrs"
        )
        for m, is_homebrew, assigned, cr_val, clamped, scores, k in results:
            tag = "  [homebrew]" if is_homebrew else ""
            if cr_val is None:
                implied_str, delta_str = "n/a", "n/a"
            else:
                prefix = (
                    "<=" if clamped == "low" else (">=" if clamped == "high" else "")
                )
                implied_str = f"{prefix}{cr_val:.2f}"
                delta_str = f"{cr_val - assigned:+.2f}"
            print(
                f"{m['name']:<32} {m['cr']:<7} {implied_str:<12} {delta_str:<8} "
                f"{scores['score']:<7.2f} {k}/{SCORED_ATTR_COUNT}{tag}"
            )
            if args.verbose:
                for cr_num in cr_order_nums:
                    f, n = composite_z(m, cr_num, attr_tiers)
                    f_str = f"{f:+.2f}" if f is not None else "n/a"
                    print(f"    CR {cr_num:<6} avg z {f_str:<7} ({n} attrs)")

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
