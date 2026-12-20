"""Write printable monster sheets: one HTML page per monster, laid out like a
character sheet, for a GM to print and mark by hand during a fight. Any
monster in the catalog, official or homebrew (content/monsters/cr_*/).

    python run_monster_sheets.py Greypaw                # every monster whose name holds "Greypaw"
    python run_monster_sheets.py "Adult Red Dragon" Lich
    python run_monster_sheets.py Wolf --exact           # only the one called exactly "Wolf"
    python run_monster_sheets.py "Goblin Warrior" --exact --count 3   # one sheet for three
    python run_monster_sheets.py --encounter goblin_warband_ambush    # a sheet per monster line

A group sheet (--count, or an encounter line with a count) prints the stat
block once, with a roster row per creature for its HP and trackers and a
numbered box per creature for each condition and use.

Sheets go to Output/MonsterSheets/<name>.html (<name>_x3.html for a group),
and an encounter's to Output/MonsterSheets/<encounter id>/.
"""

import argparse
import sys
from pathlib import Path

from combat.encounters.campaigns import SCENARIO_CAMPAIGNS
from content.monsters.catalog import catalog_monsters
from engine.creatures.combatants import ExtendedCombatantData
from presentation.monster_sheet_writer import SheetCreatures, write_monster_sheet

OUTPUT_FOLDER = Path(__file__).resolve().parent / "Output" / "MonsterSheets"

# A name that matches more monsters than this is refused rather than writing
# a sheet for each, so a typo like "a" doesn't write hundreds of pages.
MAX_MATCHES = 12


class SheetRequestError(LookupError):
    """A name or encounter that picks out no sheet to write; its text says
    why, as the script prints it."""


def matching(
    name: str, monsters: list[ExtendedCombatantData], exact: bool
) -> list[ExtendedCombatantData]:
    """The monsters whose name holds `name` (any case), or with `exact`,
    the ones called exactly that."""
    needle = name.lower()
    if exact:
        return [m for m in monsters if m.combatant_type.lower() == needle]
    return [m for m in monsters if needle in m.combatant_type.lower()]


def named_sheets(
    name: str, monsters: list[ExtendedCombatantData], exact: bool, count: int
) -> list[SheetCreatures]:
    """A sheet for `count` of each monster `name` picks out. Raises
    SheetRequestError when it picks out none, or more than MAX_MATCHES."""
    found = matching(name, monsters, exact)
    if not found:
        raise SheetRequestError(f'"{name}": no monster found')
    if len(found) > MAX_MATCHES:
        listed = ", ".join(m.combatant_type for m in found[:MAX_MATCHES])
        raise SheetRequestError(
            f'"{name}": {len(found)} matches, be more specific (or use --exact)'
            f" -> {listed}..."
        )
    return [SheetCreatures(monster, count) for monster in found]


def encounter_sheets(encounter_id: str) -> list[SheetCreatures]:
    """A sheet per monster line of the encounter in its campaign's
    encounters.py, with that line's count and name. Raises
    SheetRequestError for an unknown encounter, or a line whose stat block
    isn't a full monster stat block."""
    if encounter_id not in SCENARIO_CAMPAIGNS:
        raise SheetRequestError(f'"{encounter_id}": no encounter with that id')
    campaign = SCENARIO_CAMPAIGNS[encounter_id]
    sheets = []
    for encounter in campaign.config.encounters:
        if encounter.id != encounter_id:
            continue
        for line in encounter.monsters:
            monster = line.monster()
            if not isinstance(monster, ExtendedCombatantData):
                raise SheetRequestError(
                    f'"{encounter_id}": {line.monster.__name__} has no full stat'
                    " block to print"
                )
            sheets.append(SheetCreatures(monster, line.count, line.name))
    return sheets


def write_sheets(sheets: list[SheetCreatures], folder: Path) -> None:
    for creatures in sheets:
        path = write_monster_sheet(creatures, folder)
        print(f"{creatures.title} (CR {creatures.monster.cr}) -> {path}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("names", nargs="*", help='Monster name(s), e.g. "Greypaw"')
    parser.add_argument(
        "--exact", action="store_true", help="match whole names only, not parts"
    )
    parser.add_argument(
        "--count",
        type=int,
        default=1,
        help="how many of each monster the sheet tracks (one sheet for all)",
    )
    parser.add_argument(
        "--encounter",
        help="an encounter id from a campaign's encounters.py: a sheet per monster line",
    )
    args = parser.parse_args()
    if not args.names and not args.encounter:
        parser.error("give monster names, --encounter, or both")
    if args.count < 1:
        parser.error("--count must be at least 1")

    ok = True
    if args.encounter:
        try:
            write_sheets(
                encounter_sheets(args.encounter), OUTPUT_FOLDER / args.encounter
            )
        except SheetRequestError as error:
            print(error)
            ok = False
    if args.names:
        monsters = catalog_monsters()
        for name in args.names:
            try:
                sheets = named_sheets(name, monsters, args.exact, args.count)
            except SheetRequestError as error:
                print(error)
                ok = False
                continue
            write_sheets(sheets, OUTPUT_FOLDER)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
