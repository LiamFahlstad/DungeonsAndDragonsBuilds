"""The printable monster sheet (presentation/monster_sheet_writer.py) and the
script that finds monsters for it (run_monster_sheets.py).

Expected values are read off the stat blocks in content/monsters and the 2024
rules, worked by hand:

- Greypaw (CR 3): HP 75, AC 13 (Thick Hide), Dex 13 so Initiative +1 (score
  11), Str 18 (+4) with a +5 save, Perception +6. CR 3 is worth 700 XP with
  Proficiency Bonus +2; Bloodied at 75 // 2 = 37 HP or fewer.
- Adult Red Dragon (CR 17): 18,000 XP, Proficiency Bonus +6, Legendary
  Resistance 3/Day, Fire Breath (Recharge 5-6), immune to Fire, a spell
  save DC of 20.
- Lich (CR 21): immune to Charmed, Exhaustion, Frightened, Paralyzed and
  Poisoned.
- Goblin Warrior (CR 1/4): HP 10, worth 50 XP each.
- Vold (CR 4): Spellcasting casts Bane, Command and Blindness/Deafness, and
  his Multiattack can swap an attack for Command.
"""

import pytest

from content.monsters.cr_3.monsters_homebrew import GreypawCR3
from content.monsters.cr_4.monsters_homebrew import VoldWarlordOfTheBlackTongues
from content.monsters.cr_17.monsters import AdultRedDragon
from content.monsters.cr_21.monsters import Lich
from combat.encounters.campaigns import SCENARIO_CAMPAIGNS
from content.monsters.cr_0.monsters import GoblinWarrior
from content.monsters.catalog import catalog_monsters
from presentation.monster_sheet_writer import (
    SheetCreatures,
    monster_sheet_html,
    write_monster_sheet,
)
from run_monster_sheets import SheetRequestError, encounter_sheets, matching


@pytest.fixture(scope="module")
def greypaw_sheet() -> str:
    return monster_sheet_html(SheetCreatures(GreypawCR3()))


def test_overview_tiles_show_the_stat_block(greypaw_sheet):
    assert "<span class='hp-slash'>/</span>75" in greypaw_sheet
    assert "<span class='stat-tile-value'>13</span>" in greypaw_sheet
    assert "Thick Hide" in greypaw_sheet
    assert "<span class='stat-tile-value'>+1</span>" in greypaw_sheet
    assert "Score 11" in greypaw_sheet
    assert "<span class='stat-tile-value'>40 ft</span>" in greypaw_sheet


def test_cr_tile_has_xp_and_proficiency_bonus(greypaw_sheet):
    assert "<span class='stat-tile-value'>3</span>" in greypaw_sheet
    assert "XP 700" in greypaw_sheet
    assert (
        "<span class='stat-tile-label'>Prof. Bonus</span>"
        "<span class='stat-tile-value'>+2</span>"
    ) in greypaw_sheet


def test_bloodied_threshold(greypaw_sheet):
    assert "37 HP or fewer" in greypaw_sheet


def test_ability_tile_shows_modifier_score_and_listed_save(greypaw_sheet):
    assert (
        "<div class='ability-tile st-proficient'>\n"
        "<span class='ability-tile-name'>STR</span>\n"
        "<span class='ability-tile-mod'>+4</span>\n"
        "<span class='ability-tile-score'>18</span>\n"
        "<span class='ability-tile-extra'>Save +5</span>"
    ) in greypaw_sheet


def test_unlisted_save_is_the_ability_modifier(greypaw_sheet):
    # Cha 5: -3, no save listed.
    assert (
        "<div class='ability-tile'>\n"
        "<span class='ability-tile-name'>CHA</span>\n"
        "<span class='ability-tile-mod'>-3</span>\n"
        "<span class='ability-tile-score'>5</span>\n"
        "<span class='ability-tile-extra'>Save -3</span>"
    ) in greypaw_sheet


def test_skills_listed_in_the_stat_block_are_highlighted(greypaw_sheet):
    assert (
        "<div class='skill-entry st-proficient'>\n<div class='skill-entry-top'>\n"
        "<span class='skill-name'>Perception"
        "<span class='skill-ability-tag'>WIS</span></span>\n"
        "<span class='skill-mod'>+6</span>"
    ) in greypaw_sheet


def test_unlisted_skill_uses_the_ability_modifier(greypaw_sheet):
    # Athletics uses Str 18: +4.
    assert (
        "<div class='skill-entry'>\n<div class='skill-entry-top'>\n"
        "<span class='skill-name'>Athletics"
        "<span class='skill-ability-tag'>STR</span></span>\n"
        "<span class='skill-mod'>+4</span>"
    ) in greypaw_sheet


def test_traits_and_actions_are_listed_with_their_text(greypaw_sheet):
    assert "<h2>Traits</h2>" in greypaw_sheet
    assert "<h2>Actions</h2>" in greypaw_sheet
    assert "<span class='monster-ability-name'>Bloodied Frenzy.</span>" in greypaw_sheet
    assert "<span class='monster-ability-name'>Bite.</span>" in greypaw_sheet
    assert "<em>Hit:</em> 13 (2d8 + 4)" in greypaw_sheet


def test_sections_without_entries_are_left_out(greypaw_sheet):
    assert "<h2>Legendary Actions</h2>" not in greypaw_sheet
    assert "<h2>Spell Slots</h2>" not in greypaw_sheet


def _tracker(label: str) -> str:
    return f"<span class='status-tracker-label'>{label}</span>"


def test_a_monster_without_spells_or_death_saves_has_no_trackers_for_them(
    greypaw_sheet,
):
    assert _tracker("Concentration") not in greypaw_sheet
    assert _tracker("Death Saves") not in greypaw_sheet
    assert _tracker("Exhaustion") in greypaw_sheet


def test_a_monster_that_makes_death_saves_gets_the_tracker():
    # No catalog monster makes Death Saves; an important NPC would.
    greypaw = GreypawCR3()
    greypaw.death_saves = True
    sheet = monster_sheet_html(SheetCreatures(greypaw))
    assert _tracker("Death Saves") in sheet


def test_legendary_monster():
    sheet = monster_sheet_html(SheetCreatures(AdultRedDragon()))
    assert "XP 18,000" in sheet
    assert "<span class='stat-tile-value'>+6</span>" in sheet
    assert "<h2>Legendary Actions</h2>" in sheet
    assert "Immunities</span>Fire" in sheet
    assert "Spell Save DC</span>20" in sheet
    assert _tracker("Concentration") in sheet


def test_a_spellcaster_gets_a_card_for_each_spell_it_casts():
    sheet = monster_sheet_html(SheetCreatures(VoldWarlordOfTheBlackTongues()))
    spells = sheet.split("<h2>Spells</h2>", 1)[1]
    for spell in ("Command", "Bane", "Blindness/Deafness"):
        # Command is cast by two abilities but gets one card.
        assert spells.count(f"<span class='spell-name'>{spell} ") == 1, spell
    assert "one-word command" in spells


def test_a_monster_that_casts_nothing_has_no_spells_section(greypaw_sheet):
    assert "<h2>Spells</h2>" not in greypaw_sheet


def test_daily_uses_get_a_box_each():
    sheet = monster_sheet_html(SheetCreatures(AdultRedDragon()))
    legendary_resistance = sheet.split("Legendary Resistance (3/Day", 1)[1]
    legendary_resistance = legendary_resistance.split("</div>\n</div>", 1)[0]
    assert legendary_resistance.count('class="slot-box"') == 3
    assert "Regain all on a Long Rest." in legendary_resistance


def test_a_recharge_gets_one_box_and_says_when_it_comes_back():
    sheet = monster_sheet_html(SheetCreatures(AdultRedDragon()))
    fire_breath = sheet.split("Fire Breath (Recharge", 1)[1]
    fire_breath = fire_breath.split("</div>\n</div>", 1)[0]
    assert fire_breath.count('class="slot-box"') == 1
    assert "back on a 5–6" in fire_breath


def test_condition_immunities_are_struck_from_the_conditions_grid():
    sheet = monster_sheet_html(SheetCreatures(Lich()))
    assert (
        "<span class='status-chip status-chip-immune'>Charmed <em>immune</em></span>"
        in sheet
    )
    assert "<span class='pen-box'></span>Blinded</span>" in sheet


def test_an_exhaustion_immune_monster_has_no_exhaustion_boxes():
    sheet = monster_sheet_html(SheetCreatures(Lich()))
    assert _tracker("Exhaustion") not in sheet


def test_write_monster_sheet_names_the_file_after_the_monster(tmp_path):
    path = write_monster_sheet(SheetCreatures(GreypawCR3()), tmp_path)
    assert path == tmp_path / "greypaw.html"
    assert "<title>Greypaw</title>" in path.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def monsters():
    return catalog_monsters()


def test_a_name_finds_every_monster_holding_it(monsters):
    names = {m.combatant_type for m in matching("greypaw", monsters, exact=False)}
    assert names == {"Greypaw (Young)", "Greypaw (Grown)", "Greypaw"}


def test_exact_finds_only_the_whole_name(monsters):
    names = [m.combatant_type for m in matching("Greypaw", monsters, exact=True)]
    assert names == ["Greypaw"]


def test_catalog_holds_official_and_homebrew_monsters(monsters):
    names = {m.combatant_type for m in monsters}
    assert {"Adult Red Dragon", "Greypaw (Young)"} <= names


# ── Group sheets ─────────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def goblins_sheet() -> str:
    return monster_sheet_html(SheetCreatures(GoblinWarrior(), count=3))


def test_a_group_sheet_is_titled_with_its_count(goblins_sheet):
    assert "<h1>Goblin Warrior ×3</h1>" in goblins_sheet
    assert "XP 50 each" in goblins_sheet


def test_a_group_has_a_roster_row_per_creature_instead_of_the_hp_tile(goblins_sheet):
    for number in (1, 2, 3):
        assert f"<td class='roster-name'>Goblin Warrior {number}</td>" in goblins_sheet
    assert "<td class='roster-name'>Goblin Warrior 4</td>" not in goblins_sheet
    assert goblins_sheet.count("<span class='roster-max'>10</span>") == 3
    assert "hp-slash" not in goblins_sheet.split("<h2>Overview</h2>", 1)[1]


def test_a_group_has_a_numbered_box_per_creature_for_each_condition(goblins_sheet):
    grid = goblins_sheet.split(
        "<div class='conditions-grid conditions-grid-group'>", 1
    )[1].split("</div>", 1)[0]
    blinded = grid.split("Blinded", 1)[0].rsplit("<span class='status-chip'>", 1)[1]
    assert blinded.count("pen-box") == 3


def test_a_group_has_a_set_of_use_boxes_per_creature():
    sheet = monster_sheet_html(SheetCreatures(AdultRedDragon(), count=2))
    fire_breath = sheet.split("Fire Breath (Recharge", 1)[1]
    fire_breath = fire_breath.split("</div></div>\n</div>", 1)[0]
    assert fire_breath.count("group-uses-creature") == 2
    assert fire_breath.count('class="slot-box"') == 2
    legendary = sheet.split("<h2>Legendary Actions</h2>", 1)[1].split(
        "monster-ability", 1
    )[0]
    assert legendary.count('class="slot-box"') == 2 * 3


def test_a_named_group_numbers_its_creatures_by_that_name():
    creatures = SheetCreatures(GoblinWarrior(), count=2, name="Goblin Warrior A")
    assert creatures.names == ["Goblin Warrior A 1", "Goblin Warrior A 2"]
    assert creatures.file_name == "goblin_warrior_a_x2.html"
    assert "Goblin Warrior: Small" in monster_sheet_html(creatures)


def test_a_sheet_tracks_at_least_one_creature():
    with pytest.raises(ValueError):
        SheetCreatures(GoblinWarrior(), count=0)


def test_an_encounter_gives_a_sheet_per_monster_line():
    """Each monster line of the encounter's config, with its count and name."""
    campaign = SCENARIO_CAMPAIGNS["goblin_warband_ambush"]
    (encounter,) = [
        e for e in campaign.config.encounters if e.id == "goblin_warband_ambush"
    ]
    sheets = encounter_sheets("goblin_warband_ambush")
    assert [(s.base_name, s.count) for s in sheets] == [
        (line.name, line.count) for line in encounter.monsters
    ]


def test_an_unknown_encounter_is_refused():
    with pytest.raises(SheetRequestError):
        encounter_sheets("no_such_encounter")
