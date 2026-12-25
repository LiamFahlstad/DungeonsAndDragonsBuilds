"""The interactive sheet shows the character's uses at its current level."""

import re

from builds.characters.y2024_bard_glamour_iselle_moonweave import (
    Y2024BardGlamourIselleMoonweaveCharacterBuilder,
)
from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder,
)
from builds.characters.y2024_fighter_battle_master_reynard_steelvow import (
    Y2024FighterBattleMasterReynardSteelvowCharacterBuilder,
)
from builds.characters.y2024_rogue_assassin_pc3 import (
    Y2024RogueAssassinPC3CharacterBuilder,
)
from builds.characters.y2024_warlock_archfey_caelum_bladefey import (
    Y2024WarlockArchfeyCaelumBladefeyCharacterBuilder,
)
from rules.abilities import Ability
from sheets.interactive_sheet_writer import (
    INTERACTIVE_PAGE,
    InteractiveCharacterSheetWriter,
)


def test_level_3_barbarian_has_three_rage_boxes_and_three_hit_dice(tmp_path):
    character = Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder().build()
    assert character.character_level == 3

    InteractiveCharacterSheetWriter().write_character_sheet(
        character, output_folder=str(tmp_path)
    )
    page = (tmp_path / INTERACTIVE_PAGE).read_text(encoding="utf-8")

    # Barbarian table, level 3: 3 Rages; one d12 Hit Die per Barbarian level.
    # Count the boxes by their saved-state keys.
    assert len(set(re.findall(r"data-key='use:Rage:(\d+)'", page))) == 3
    assert len(set(re.findall(r"data-key='hit-dice:D12:(\d+)'", page))) == 3


def _group_of(page: str, feature_name: str) -> str:
    """The title of the Features section group a feature's row is in."""
    row = page.index(f"<span class='row-name'>{feature_name}</span>")
    heading = page.rindex("<div class='group'><h2>", 0, row)
    start = heading + len("<div class='group'><h2>")
    return page[start : page.index("</h2>", start)]


def test_features_are_grouped_by_trigger(tmp_path):
    character = Y2024FighterBattleMasterReynardSteelvowCharacterBuilder().build()

    InteractiveCharacterSheetWriter().write_character_sheet(
        character, output_folder=str(tmp_path)
    )
    page = (tmp_path / INTERACTIVE_PAGE).read_text(encoding="utf-8")

    # Second Wind: "As a Bonus Action". Action Surge: "On your turn, you can
    # take one additional action" - it costs none. Resourceful: "whenever you
    # finish a Long Rest". Weapon Mastery only changes your attacks.
    assert _group_of(page, "Second Wind") == "Bonus Actions"
    assert _group_of(page, "Action Surge") == "No Action"
    assert _group_of(page, "Resourceful") == "After a Long Rest"
    assert _group_of(page, "Weapon Mastery") == "Passive"


def test_fighting_styles_and_invocations_are_rows(tmp_path):
    fighter = Y2024FighterBattleMasterReynardSteelvowCharacterBuilder().build()
    warlock = Y2024WarlockArchfeyCaelumBladefeyCharacterBuilder().build()

    pages = {}
    for name, character in (("fighter", fighter), ("warlock", warlock)):
        InteractiveCharacterSheetWriter().write_character_sheet(
            character, output_folder=str(tmp_path / name)
        )
        pages[name] = (tmp_path / name / INTERACTIVE_PAGE).read_text(encoding="utf-8")

    assert [style.name for style in fighter.fighting_styles] == ["Defense"]
    assert _group_of(pages["fighter"], "Defense") == "Fighting Styles"
    # Agonizing Blast, Player's Handbook 2024: "Prerequisite: Level 2+ Warlock".
    page = pages["warlock"]
    assert _group_of(page, "Agonizing Blast") == "Invocations"
    name = page.index("<span class='row-name'>Agonizing Blast</span>")
    head = page[name : page.index("</summary>", name)]
    assert "<span class='row-meta'>Warlock Level 2+</span>" in head


def test_a_tool_proficiency_row_shows_its_check_bonus_and_item(tmp_path):
    character = Y2024RogueAssassinPC3CharacterBuilder().build()

    InteractiveCharacterSheetWriter().write_character_sheet(
        character, output_folder=str(tmp_path)
    )
    page = (tmp_path / INTERACTIVE_PAGE).read_text(encoding="utf-8")

    # Tool proficiency: add the Proficiency Bonus to an ability check with
    # the tool; Thieves' Tools checks use Dexterity.
    tools = page[page.index("<h2>Tool Proficiencies</h2>") :]
    name = tools.index("<span class='row-name'>Thieves&#x27; Tools</span>")
    row = tools[name : tools.index("</summary>", name)]
    bonus = (
        character.get_ability_modifier(Ability.DEXTERITY)
        + character.get_proficiency_bonus()
    )
    assert "<span class='chip'>DEX</span>" in row
    assert f"<b class='tool-bonus'>{bonus:+}</b>" in row
    # She owns them: the row links to their item row, which is a Tools row.
    number = re.search(r"href='#item-(\d+)'>In Tools</a>", row)[1]
    assert f"id='item-{number}'" in page
    assert _group_of(page, "Thieves&#x27; Tools") == "Tools"


def test_any_number_of_a_stack_can_be_carried(tmp_path):
    character = Y2024BardGlamourIselleMoonweaveCharacterBuilder().build()

    InteractiveCharacterSheetWriter().write_character_sheet(
        character, output_folder=str(tmp_path)
    )
    page = (tmp_path / INTERACTIVE_PAGE).read_text(encoding="utf-8")

    # She owns 9 Rations, 1 slot each: carried can be set from 0 to 9, all 9
    # at first, saved under the item's key.
    name = page.index("<span class='row-name'>Rations</span>")
    start = page.rindex("<details class='row item-row'", 0, name)
    row = page[start : page.index("</summary>", start)]
    number = re.match(r"<details class='row item-row' id='item-(\d+)'", row)[1]
    values = re.findall(
        rf"<input type='radio' class='counter-radio' name='carry-{number}' "
        rf"id='carry-{number}-(\d+)' value='\d+' data-key='carry:Rations:0'( checked)?",
        row,
    )
    assert [int(value) for value, _ in values] == list(range(10))
    assert [int(value) for value, checked in values if checked] == [9]
    assert "/9</span>" in row

    # The meter has a cell per Ration; Ration n (from 0) hides while fewer
    # than n + 1 are carried, i.e. while a radio before n + 1's is checked.
    cells = re.findall(rf"carry-i{number}-c(\d+)' href", page)
    assert cells == [str(copy) for copy in range(9)]
    for copy in range(9):
        assert (
            f"body:has([name=carry-{number}]:checked ~ #carry-{number}-{copy + 1}) "
            f".carry-i{number}-c{copy} {{ display: none; }}"
        ) in page
