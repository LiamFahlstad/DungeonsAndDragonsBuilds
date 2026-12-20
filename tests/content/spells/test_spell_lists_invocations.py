"""
Class spell lists (the spell classes' rules, read through
character_content/spells/lists.py), Eldritch Invocations
(character_content/invocations/), and equipment Packs (character_content/items/packs.py).

Expected values come from:
  - The PHB spell-level/class-list rules, transcribed by hand for the spot
    checks (comments cite the spell).
  - The raw spell-compendium JSON files (spells_dnd2024.json, spells_aidedd.json,
    spells_dnd5e.json) read directly with `json.load` in this file -- NOT via
    the engine's SpellFactory -- as an independent source of each spell's
    canonical level/class list, to cross-check the spell classes' rules
    (character_content/spells/spell_classes/), which the lists read.
  - The raw invocations.json file, read directly, cross-checked against
    character_content/invocations/definitions.py tiers.
  - The 2024 PHB Warlock "Invocations Known" table, transcribed by hand.
  - The 2024 PHB equipment pack contents, transcribed by hand, for
    character_content/items/packs.py (the base classes that hand out the packs
    follow the 2024 PHB).

This codebase's base classes follow the 2024 PHB (see CLAUDE.md guidance), and
the spell lists are a single, edition-unified set (there is no separate
2014/2024 split for spell lists in this codebase).
"""

import json

import attr
import pytest

import character_content.classes.base_classes.warlock_base as WarlockBase
import character_content.invocations.definitions as InvocationDefs
from character_content.items import packs
from character_content.spells import lists
from character_content.spells import spell_classes as Spells
from character_content.spells.spell_factory import ClassSpell


def bug(reason):
    return pytest.mark.xfail(strict=True, reason=f"BUG: {reason}")


SPELLS_DIR = "character_content/spells"
INVOCATIONS_JSON = "character_content/invocations/invocations.json"


def _load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _raw_spell_data():
    """Merge the three raw spell JSON files, lowest priority first, mirroring
    SpellFactory's own priority order (dnd2024 > aidedd > dnd5e) but reading
    the files directly rather than calling SpellFactory."""
    merged = {}
    for fname in ("spells_dnd5e.json", "spells_aidedd.json", "spells_dnd2024.json"):
        merged.update(_load_json(f"{SPELLS_DIR}/{fname}"))
    return merged


# ---------------------------------------------------------------------------
# Data-integrity checks: every spell class's level and class list against the
# raw JSON it was converted from. The lists read these rules, so a spell is
# on Lists.WIZARD[3] exactly when its JSON says it's a level 3 Wizard spell.
# ---------------------------------------------------------------------------


class TestSpellListDataIntegrity:
    def test_every_spell_class_exists_in_spell_json_sources(self):
        """Every spell class names a real spell in one of the raw compendium
        JSON files (catches typos and renamed/removed spells)."""
        data = _raw_spell_data()
        missing = [
            spell.rules.name
            for spell in ClassSpell.all_classes()
            if spell.rules.name not in data
        ]
        assert missing == []

    def test_level_matches_spell_json_level(self):
        data = _raw_spell_data()
        mismatches = [
            (spell.rules.name, data[spell.rules.name].get("level"), spell.rules.level)
            for spell in ClassSpell.all_classes()
            if spell.rules.name in data
            and data[spell.rules.name].get("level") != spell.rules.level
        ]
        assert mismatches == []

    def test_class_lists_match_spell_json_classes(self):
        """The classes whose lists a spell is on are the ones its raw JSON
        names. "Wizard (Dunamancy)" is a Wizard spell with a note (DI-063)."""
        data = _raw_spell_data()
        mismatches = []
        for spell in ClassSpell.all_classes():
            record = data.get(spell.rules.name)
            if record is None or not record.get("classes"):
                continue
            expected = {c.split(" (")[0] for c in record["classes"]}
            actual = {c.value for c in spell.rules.classes}
            if expected != actual:
                mismatches.append((spell.rules.name, sorted(expected), sorted(actual)))
        assert mismatches == []


# ---------------------------------------------------------------------------
# Hand-picked spot checks (independent of any JSON file -- straight from PHB
# knowledge of well-known, edition-stable spells).
# ---------------------------------------------------------------------------

# (class list, correct level, spell) -- levels per 2014/2024 PHB (these
# particular spells did not change level between editions).
SPOT_CHECKS = [
    ("WIZARD", 1, Spells.MagicMissile),
    ("WIZARD", 3, Spells.Fireball),
    ("WIZARD", 9, Spells.Wish),
    ("SORCERER", 3, Spells.Fireball),
    ("SORCERER", 4, Spells.Polymorph),
    ("CLERIC", 1, Spells.CureWounds),
    ("CLERIC", 1, Spells.Bless),
    ("CLERIC", 2, Spells.SpiritualWeapon),
    ("BARD", 0, Spells.ViciousMockery),
    ("DRUID", 1, Spells.Goodberry),
    ("DRUID", 2, Spells.Moonbeam),
    ("RANGER", 1, Spells.HuntersMark),
    ("WARLOCK", 0, Spells.EldritchBlast),
    ("WARLOCK", 3, Spells.Counterspell),
]


class TestSpellListSpotChecks:
    @pytest.mark.parametrize(
        "list_name,level,spell",
        SPOT_CHECKS,
        ids=[f"{n}-{lv}-{s.__name__}" for n, lv, s in SPOT_CHECKS],
    )
    def test_spell_is_in_its_correct_level_list_and_no_other(
        self, list_name, level, spell
    ):
        class_list = getattr(lists, list_name)
        assert spell in class_list[level]
        assert spell in set(class_list[level])
        for other in range(0, 10):
            if other != level:
                assert (
                    spell not in class_list[other]
                ), f"{spell.rules.name} incorrectly also listed at level {other}"


# ---------------------------------------------------------------------------
# Invocations: data integrity between definitions.py tiers and invocations.json
# ---------------------------------------------------------------------------

INVOCATION_TIERS = {
    "InvocationsLevel0": 0,
    "InvocationsLevel2": 2,
    "InvocationsLevel5": 5,
    "InvocationsLevel7": 7,
    "InvocationsLevel9": 9,
    "InvocationsLevel12": 12,
    "InvocationsLevel15": 15,
}


class TestInvocationDataIntegrity:
    def test_every_invocation_tier_matches_its_json_level(self):
        data = _load_json(INVOCATIONS_JSON)
        mismatches = []
        for enum_name, expected_level in INVOCATION_TIERS.items():
            enum_cls = getattr(InvocationDefs, enum_name)
            for m in enum_cls:
                record = data.get(m.value)
                if record is None:
                    mismatches.append((enum_name, m.value, "missing from JSON"))
                elif record["level"] != expected_level:
                    mismatches.append(
                        (enum_name, m.value, record["level"], expected_level)
                    )
        assert mismatches == []

    def test_no_invocation_missing_from_definitions_enums(self):
        """Every invocation in the JSON must be reachable through one of the
        definitions.py tier enums (otherwise it could never be selected)."""
        data = _load_json(INVOCATIONS_JSON)
        all_enum_values = set()
        for enum_name in INVOCATION_TIERS:
            enum_cls = getattr(InvocationDefs, enum_name)
            all_enum_values |= {m.value for m in enum_cls}
        assert set(data.keys()) - all_enum_values == set()

    def test_no_duplicate_invocation_across_tiers(self):
        seen = []
        for enum_name in INVOCATION_TIERS:
            enum_cls = getattr(InvocationDefs, enum_name)
            seen.extend(m.value for m in enum_cls)
        assert len(seen) == len(set(seen))

    # Pact-gated invocations: the PHB requires a specific Pact Boon before
    # these can be selected. This only checks the JSON's own prerequisite
    # text is correct/self-consistent; add_invocation() does not actually
    # enforce these prerequisites anywhere (see report).
    @pytest.mark.parametrize(
        "invocation_name,required_pact_text",
        [
            ("Thirsting Blade", "Pact of the Blade"),
            ("Eldritch Smite", "Pact of the Blade"),
            ("Lifedrinker", "Pact of the Blade"),
            ("Investment of the Chain Master", "Pact of the Chain"),
            ("Gift of the Protectors", "Pact of the Tome"),
            ("Devouring Blade", "Thirsting Blade"),
        ],
    )
    def test_pact_gated_invocation_prerequisite_text(
        self, invocation_name, required_pact_text
    ):
        data = _load_json(INVOCATIONS_JSON)
        assert required_pact_text in data[invocation_name]["prerequisite"]

    def test_warlock_level_gated_invocation_prerequisite_text(self):
        """Spot check: every tiered invocation's prerequisite text names the
        correct minimum Warlock level (except the three at-will Pact Boons
        and Armor of Shadows/Eldritch Mind, which have no prerequisite)."""
        data = _load_json(INVOCATIONS_JSON)
        for enum_name, level in INVOCATION_TIERS.items():
            if level == 0:
                continue
            enum_cls = getattr(InvocationDefs, enum_name)
            for m in enum_cls:
                prereq = data[m.value]["prerequisite"]
                assert (
                    f"Level {level}+ Warlock" in prereq
                ), f"{m.value} (tier {level}) prerequisite text is {prereq!r}"


# ---------------------------------------------------------------------------
# Warlock "Invocations Known" cumulative count, 2024 PHB.
# ---------------------------------------------------------------------------

# 2024 PHB Warlock class table, "Invocations Known" column, transcribed by hand.
PHB_2024_WARLOCK_INVOCATIONS_KNOWN = {
    1: 1,
    2: 3,
    3: 3,
    4: 3,
    5: 5,
    6: 5,
    7: 6,
    8: 6,
    9: 7,
    10: 7,
    11: 7,
    12: 8,
    13: 8,
    14: 8,
    15: 9,
    16: 9,
    17: 9,
    18: 10,
    19: 10,
    20: 10,
}


def _invocation_slots_granted_at_level(level: int) -> int:
    """Count how many invocation-typed fields WarlockLevel<level> actually
    grants, by inspecting the real attr.dataclass fields (not by
    reimplementing the PHB table)."""
    cls = getattr(WarlockBase, f"WarlockLevel{level}")
    fields = attr.fields(cls)
    return sum(1 for f in fields if f.type and "Invocation" in str(f.type))


class TestWarlockInvocationsKnown:
    @pytest.mark.parametrize("level", range(1, 21))
    def test_cumulative_invocations_known(self, level):
        granted_by_level = {
            lvl: _invocation_slots_granted_at_level(lvl) for lvl in range(1, level + 1)
        }
        cumulative = sum(granted_by_level.values())
        assert cumulative == PHB_2024_WARLOCK_INVOCATIONS_KNOWN[level]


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
