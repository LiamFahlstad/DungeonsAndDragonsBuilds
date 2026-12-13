"""Regenerate Combat/Tools/monster_cr_distributions.html.

Imports every CR_*/monsters.py (official) and CR_*/monsters_homebrew.py
(homebrew) stat block, computes per-CR-tier means and standard deviations
(HP, AC, the six ability scores, attack roll bonus, damage per hit,
multiattack-aware damage per round, per-ability saving throw modifiers,
save DC, action economy, and defensive tags) from the *official* monsters
only, and writes a self-contained interactive HTML report:

  - a ridgeline (joyplot) chart per attribute showing the fitted normal
    distribution for each CR tier, with real stat blocks plotted as dots
  - a "power score" leaderboard: every monster (official AND homebrew) gets
    a 0-1 percentile score from how far its stats sit from its CR tier's
    fitted mean, in standard deviations

Homebrew monsters are scored against the official distributions but never
used to fit them -- so this is exactly the tool to check a new homebrew
monster against: does it look like it belongs at the CR you gave it?

Run from the repo root:
    python -m Combat.Tools.generate_monster_cr_distributions
Writes Combat/Tools/monster_cr_distributions.html
"""

import json
import re
import sys
from pathlib import Path

from Combat.Tools.monster_stats import extract_all

TEMPLATE_HTML = (
    Path(__file__).resolve().parent / "monster_cr_distributions_template.html"
)
OUTPUT_HTML = Path(__file__).resolve().parent / "monster_cr_distributions.html"

PLACEHOLDER = "__MONSTER_DATA_JSON__"


def main() -> None:
    data, errors = extract_all()

    print(
        f"Extracted {len(data.monsters)} official monsters, "
        f"{len(data.homebrew)} homebrew monsters, "
        f"{len(data.cr_order)} CR tiers",
        file=sys.stderr,
    )
    if errors:
        print(f"{len(errors)} errors:", file=sys.stderr)
        for e in errors:
            print("  " + e, file=sys.stderr)

    if not TEMPLATE_HTML.exists():
        raise SystemExit(
            f"Template not found: {TEMPLATE_HTML}\n"
            "This holds the report's HTML/CSS/JS shell with a "
            f"{PLACEHOLDER} marker where the monster data gets spliced in. "
            "It should be checked in alongside this script."
        )

    template = TEMPLATE_HTML.read_text(encoding="utf-8")
    payload = json.dumps(data.as_json(), separators=(",", ":"))

    pattern = re.compile(re.escape(PLACEHOLDER))
    output, n = pattern.subn(lambda _m: payload, template)
    if n != 1:
        raise SystemExit(
            f"Expected exactly one {PLACEHOLDER} marker in the template, found {n}."
        )

    OUTPUT_HTML.write_text(output, encoding="utf-8")
    print(f"Wrote {OUTPUT_HTML} ({len(output):,} bytes)", file=sys.stderr)


if __name__ == "__main__":
    main()
