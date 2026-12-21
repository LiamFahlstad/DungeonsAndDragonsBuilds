"""The interactive sheet shows the character's uses at its current level."""

import re

from builds.characters.y2024_barbarian_berserker_ymira_skullcrusher import (
    Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder,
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
