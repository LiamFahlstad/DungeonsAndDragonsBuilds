"""Print the combat effects a stat-block ability's text gives, as Python: a
draft for a hand-written monster's ability, to check and fix.

    python -m combat.tools.draft_monster_effects "Bite" "Melee Attack Roll: +5, reach 5 ft. Hit: 7 (1d8 + 3) Piercing damage."
"""

import sys

from character_content.spells.spell_class_converter import source_of
from combat.fight.monster_effect_text import read_effects


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(
            'usage: python -m combat.tools.draft_monster_effects "<name>" "<description>"',
            file=sys.stderr,
        )
        return 2
    effects = read_effects(*argv)
    print(f"combat_effects={source_of(effects)}," if effects else "(nothing to apply)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
