"""Equipment packs (content/items/packs.py) against the 2024 PHB pack contents,
transcribed by hand."""

import pytest
from content.items import packs

# ---------------------------------------------------------------------------
# Equipment packs vs. the 2024 PHB pack contents (Chapter 6, Adventuring Gear).
# The base classes follow the 2024 PHB, and the 2024 packs differ substantially
# from the 2014 PHB p.151 table (e.g. 2024 Explorer's Pack has 2 Flasks of Oil).
# ---------------------------------------------------------------------------


def _pack_contents(pack: packs.Pack) -> dict:
    """{item class name: quantity} for a pack's get_items()."""
    contents = {}
    for item, quantity in pack.get_items():
        contents[type(item).__name__] = contents.get(type(item).__name__, 0) + quantity
    return contents


PHB_2024_PACKS = {
    "DungeoneersPack": {
        "Backpack": 1,
        "Caltrops": 1,
        "Crowbar": 1,
        "FlasksOfOil": 2,
        "Rations": 10,
        "Rope": 1,
        "Tinderbox": 1,
        "Torch": 10,
        "Waterskin": 1,
    },
    "EntertainersPack": {
        "Backpack": 1,
        "Bedroll": 1,
        "Bell": 1,
        "BullseyeLantern": 1,
        "Costume": 3,
        "Mirror": 1,
        "FlasksOfOil": 8,
        "Rations": 9,
        "Tinderbox": 1,
        "Waterskin": 1,
    },
    "BurglarsPack": {
        "Backpack": 1,
        "BallBearings": 1,
        "Bell": 1,
        "Candle": 10,
        "Crowbar": 1,
        "HoodedLantern": 1,
        "FlasksOfOil": 7,
        "Rations": 5,
        "Rope": 1,
        "Tinderbox": 1,
        "Waterskin": 1,
    },
    "DiplomatsPack": {
        "Chest": 1,
        "FineClothes": 1,
        "Ink": 1,
        "InkPen": 5,
        "Lamp": 1,
        "MapOrScrollCase": 2,
        "FlasksOfOil": 4,
        "Paper": 5,
        "Parchment": 5,
        "Perfume": 1,
        "Tinderbox": 1,
    },
    "ExplorersPack": {
        "Backpack": 1,
        "Bedroll": 1,
        "FlasksOfOil": 2,
        "Rations": 10,
        "Rope": 1,
        "Tinderbox": 1,
        "Torch": 10,
        "Waterskin": 1,
    },
    "PriestsPack": {
        "Backpack": 1,
        "Blanket": 1,
        "HolyWater": 1,
        "Lamp": 1,
        "Rations": 7,
        "Robe": 1,
        "Tinderbox": 1,
    },
    "ScholarsPack": {
        "Backpack": 1,
        "Book": 1,
        "Ink": 1,
        "InkPen": 1,
        "Lamp": 1,
        "FlasksOfOil": 10,
        "Parchment": 10,
        "Tinderbox": 1,
    },
}


@pytest.mark.parametrize("pack_name", sorted(PHB_2024_PACKS))
def test_pack_matches_2024_phb(pack_name):
    pack = getattr(packs, pack_name)()
    assert _pack_contents(pack) == PHB_2024_PACKS[pack_name]
