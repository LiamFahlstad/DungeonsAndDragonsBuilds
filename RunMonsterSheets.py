"""Write printable monster sheets: one HTML page per monster, laid out like a
character sheet, for a GM to print and mark by hand during a fight. Any
monster in the catalog, official or homebrew (Combat/Monsters/CR_*/).

    python RunMonsterSheets.py Greypaw                # every monster whose name holds "Greypaw"
    python RunMonsterSheets.py "Adult Red Dragon" Lich
    python RunMonsterSheets.py Wolf --exact           # only the one called exactly "Wolf"

Sheets go to Output/MonsterSheets/<name>.html.
"""

import argparse
import sys
from pathlib import Path

from Combat.Monsters.catalog import catalog_monsters
from Model.Creatures.Combatants import ExtendedCombatantData
from Presentation.MonsterSheetWriter import write_monster_sheet

OUTPUT_FOLDER = Path(__file__).resolve().parent / "Output" / "MonsterSheets"

# A name that matches more monsters than this is refused rather than writing
# a sheet for each, so a typo like "a" doesn't write hundreds of pages.
MAX_MATCHES = 12


def matching(
    name: str, monsters: list[ExtendedCombatantData], exact: bool
) -> list[ExtendedCombatantData]:
    """The monsters whose name holds `name` (any case), or with `exact`,
    the ones called exactly that."""
    needle = name.lower()
    if exact:
        return [m for m in monsters if m.combatant_type.lower() == needle]
    return [m for m in monsters if needle in m.combatant_type.lower()]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("names", nargs="+", help='Monster name(s), e.g. "Greypaw"')
    parser.add_argument(
        "--exact", action="store_true", help="match whole names only, not parts"
    )
    args = parser.parse_args()

    monsters = catalog_monsters()
    ok = True
    for name in args.names:
        found = matching(name, monsters, args.exact)
        if not found:
            print(f'"{name}": no monster found')
            ok = False
            continue
        if len(found) > MAX_MATCHES:
            listed = ", ".join(m.combatant_type for m in found[:MAX_MATCHES])
            print(
                f'"{name}": {len(found)} matches, be more specific (or use --exact)'
                f" -> {listed}..."
            )
            ok = False
            continue
        for monster in found:
            path = write_monster_sheet(monster, OUTPUT_FOLDER)
            print(f"{monster.combatant_type} (CR {monster.cr}) -> {path}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
