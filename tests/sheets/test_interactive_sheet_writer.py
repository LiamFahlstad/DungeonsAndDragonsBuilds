"""The interactive sheet shows the character's uses at its current level."""

import re

from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder,
)
from builds.characters.y2024_fighter_battle_master_reynard_steelvow import (
    Y2024FighterBattleMasterReynardSteelvowCharacterBuilder,
)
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
    # A tracker shows in Resources and on its feature row: count its boxes.
    assert len(set(re.findall(r"data-key='use:Rage:(\d+)'", page))) == 3
    assert len(set(re.findall(r"data-key='hit-dice:D12:(\d+)'", page))) == 3
    # Rage regains one use on a short rest and all on a long rest.
    assert "data-reset='long' data-short-regain='1'><input" in page


def _group_of(page: str, feature_name: str) -> str:
    """The title of the Features tab group a feature's row is in."""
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
