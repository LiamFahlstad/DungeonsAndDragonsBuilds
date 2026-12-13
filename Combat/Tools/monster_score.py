"""Quick CLI: print a monster's CR-relative power score.

Same statistical model as generate_monster_cr_distributions.py -- each CR
tier's mean and standard deviation (HP, AC, the six ability scores, attack
roll bonus, damage per hit, multiattack-aware damage per round,
per-ability saving throw modifiers, save DC, action economy, and
defensive tags) are fit from
the *official* monsters.py stat blocks only, then the monster you name
(official or homebrew) is scored by how many standard deviations its stats
sit from that tier's mean (0.5 = exactly average for its CR).

Those per-attribute z-scores are combined into a single number several
different ways (see AGGREGATIONS below) -- "score" is the original combined
significance score, the rest are alternate views of the same underlying
z-scores, printed alongside it.

Usage (from the repo root):
    python Combat/Tools/monster_score.py "Air Elemental" "Barbed Devil"
    python Combat/Tools/monster_score.py --verbose "Priest of the Black Tongues"
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from Combat.Tools.monster_stats import (  # noqa: E402
    AGGREGATIONS,
    SCORED_ATTR_COUNT,
    build_stats,
    extract_all,
    find_matches,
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
        help="show the per-attribute z-score breakdown",
    )
    args = parser.parse_args()

    data, errors = extract_all()
    for e in errors:
        print(f"warning: {e}", file=sys.stderr)
    stats = build_stats(data.monsters)

    ok = True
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

        match = matches[0]
        m = match.monster
        score = score_monster(m, stats)
        tag = "  [homebrew]" if match.homebrew else ""
        print(
            f"{m.name:<32} CR {m.cr:<5} "
            f"({score.scored_count}/{SCORED_ATTR_COUNT} scored attrs){tag}"
        )
        cols = [f"{key} {score.scores[key]:.2f}" for key, _desc in AGGREGATIONS]
        per_row = 4
        for i in range(0, len(cols), per_row):
            print(
                "    " + "   ".join(f"{c:<14}" for c in cols[i : i + per_row]).rstrip()
            )
        if args.verbose:
            for reading in score.readings:
                label, v, tier = reading.attribute.label, reading.value, reading.tier
                v_str = f"{v:.1f}" if isinstance(v, float) else str(v)
                if tier is None or reading.z is None:
                    print(
                        f"    {label:<7} {v_str:>6}   n/a (insufficient CR-tier data)"
                    )
                else:
                    print(
                        f"    {label:<7} {v_str:>6}   mean {tier.mean:6.1f}  "
                        f"median {tier.median:6.1f}  sd {tier.std:5.1f}   "
                        f"min {tier.low:6.1f}  max {tier.high:6.1f}   z {reading.z:+.2f}"
                    )

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
